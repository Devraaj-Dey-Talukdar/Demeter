"""DEMETER sensor monitor.

This process is the sole owner of the Arduino serial port. Sensor readings are
validated and persisted immediately; optional Ollama analysis runs in a
background worker so a slow model cannot stall telemetry collection.
"""
import queue
import sys
import threading
import time
from datetime import datetime

from .ai_engine import call_ai
from .config import AI_ANALYSIS_INTERVAL, AI_COOLDOWN, SERIAL_PORT
from .database import (
    init_database, save_reading, update_ai_response, update_ai_triggered,
)
from .environment import analyze_environment, build_ai_prompt
from .serial_reader import connect_arduino, read_sensor_data
from .validator import validate_reading


def _ai_worker(tasks, stop_token):
    while True:
        task = tasks.get()
        try:
            if task is stop_token:
                return
            reading_id, prompt = task
            print(f"[AI] Analysing reading #{reading_id} in background...")
            answer = call_ai(prompt)
            update_ai_response(reading_id, answer)
            print(f"[AI] Result for reading #{reading_id}:\n{answer}")
        except Exception as exc:
            print(f"[AI ERROR] Background analysis failed: {exc}")
        finally:
            tasks.task_done()


def run_monitor():
    print("=" * 70)
    print("             DEMETER v0.2 - Environmental Monitor")
    print("=" * 70)
    print(f"Port: {SERIAL_PORT} | Serial timeout: 2.5s | AI cooldown: {AI_COOLDOWN}s")
    print("Sensor data is saved before optional AI analysis.")
    print("Press Ctrl+C to stop.")
    print("=" * 70)

    init_database()
    ser = connect_arduino()
    if ser is None:
        print(f"[FATAL] Cannot connect to Arduino. Check {SERIAL_PORT}.")
        return

    tasks = queue.Queue(maxsize=2)
    stop_token = object()
    worker = threading.Thread(
        target=_ai_worker,
        args=(tasks, stop_token),
        name="demeter-ai-worker",
        daemon=True,
    )
    worker.start()

    last_status = None
    last_ai_time = 0.0
    first_reading = True
    error_count = 0

    try:
        while True:
            timestamp = datetime.now().strftime("%H:%M:%S")
            data = read_sensor_data(ser)

            if data is None:
                error_count += 1
                if error_count in (1, 5):
                    print(f"[{timestamp}] [WARN] No valid sensor JSON ({error_count} consecutive)")
                if error_count >= 20:
                    print("[FATAL] 20 consecutive serial read failures. Stopping monitor.")
                    break
                continue

            error_count = 0

            valid, error = validate_reading(
                data["temperature"],
                data["humidity"],
                data["soil_moisture"],
                data["soil_raw"],
                data["light_raw"],
                data["light_index"],
            )
            if not valid:
                print(f"[{timestamp}] [INVALID] {error}")
                continue

            env = analyze_environment(
                data["temperature"],
                data["humidity"],
                data["soil_moisture"],
                data["light_index"],
            )

            print(
                f"[{timestamp}] "
                f"{env['temperature']:.1f}°C ({env['temperature_status']}) | "
                f"{env['humidity']:.1f}% ({env['humidity_status']}) | "
                f"Soil: {env['soil_moisture']} ({env['soil_status']}) | "
                f"Light: {data['light_raw']} ADC / {env['light_index']} "
                f"({env['light_status']}) | Overall: {env['overall_status']}"
            )

            now = time.monotonic()
            status_changed = env["overall_status"] != last_status
            interval_elapsed = now - last_ai_time >= AI_ANALYSIS_INTERVAL
            cooldown_elapsed = now - last_ai_time >= AI_COOLDOWN
            should_analyse = first_reading or interval_elapsed or (status_changed and cooldown_elapsed)

            reading_id = save_reading(
                data["temperature"],
                data["humidity"],
                data["soil_raw"],
                data["soil_moisture"],
                env["temperature_status"],
                env["humidity_status"],
                env["soil_status"],
                env["overall_status"],
                ai_triggered=should_analyse,
                ai_response=None,
                light_raw=data["light_raw"],
                light_index=data["light_index"],
                light_status=env["light_status"],
            )

            if should_analyse:
                try:
                    tasks.put_nowait((reading_id, build_ai_prompt(env)))
                    last_ai_time = now
                    first_reading = False
                    print(f"[{timestamp}] [AI] Queued analysis for reading #{reading_id}.")
                except queue.Full:
                    update_ai_triggered(reading_id, False)
                    print(f"[{timestamp}] [AI SKIP] Analysis queue full; sensor data was saved.")

            last_status = env["overall_status"]

    except KeyboardInterrupt:
        print("\n[OK] Stopped by user.")
    finally:
        try:
            ser.close()
        except Exception:
            pass
        # Do not wait indefinitely for an Ollama request during shutdown.
        try:
            tasks.put_nowait(stop_token)
        except queue.Full:
            pass
        print("[OK] Arduino disconnected.")


if __name__ == "__main__":
    run_monitor()
