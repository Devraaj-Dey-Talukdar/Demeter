import time
import sys
from datetime import datetime
import requests

from config import POLL_INTERVAL, OLLAMA_URL, OLLAMA_MODEL, AI_COOLDOWN
from serial_reader import connect_arduino, read_sensor_data
from validator import validate_reading
from database import init_database, save_reading


def analyze_environment(temperature, humidity, soil_moisture):

    # Temperature status
    if temperature >= 35:
        temp_status = "HIGH"
    elif temperature >= 30:
        temp_status = "ELEVATED"
    elif temperature < 15:
        temp_status = "LOW"
    else:
        temp_status = "NORMAL"

    # Humidity status
    if humidity >= 80:
        hum_status = "VERY HIGH"
    elif humidity >= 60:
        hum_status = "HIGH"
    elif humidity < 30:
        hum_status = "LOW"
    else:
        hum_status = "NORMAL"

    # Soil status
    # Must remain consistent with the Arduino classification.

    if soil_moisture <= 15:
        soil_status = "DRY"
    elif soil_moisture <= 35:
        soil_status = "DRYISH"
    elif soil_moisture <= 70:
        soil_status = "MOIST"
    else:
        soil_status = "WET"

    # Overall status
    if temperature >= 35 or humidity >= 80 or soil_moisture <= 15:
        overall = "CONCERNING"

    elif temperature >= 30 or humidity >= 60 or soil_moisture <= 35:
        overall = "ELEVATED"

    else:
        overall = "NORMAL"

    return {
        "temperature": temperature,
        "humidity": humidity,
        "soil_moisture": soil_moisture,
        "temperature_status": temp_status,
        "humidity_status": hum_status,
        "soil_status": soil_status,
        "overall_status": overall
    }


def build_ai_prompt(env):
    return f"""You are Demeter, an environmental intelligence system.

SENSOR DATA:
- Temperature: {env['temperature']}°C ({env['temperature_status']})
- Humidity: {env['humidity']}% ({env['humidity_status']})
- Soil Moisture: {env['soil_moisture']}% ({env['soil_status']})

OVERALL STATUS: {env['overall_status']}

Provide:
1. One-sentence environmental summary
2. What the readings mean
3. Potential concerns
4. Practical recommendations for plants/soil

RULES:
- Do not invent data.
- Do not claim medical diagnoses.
- Be concise (under 150 words).
- Base recommendations on the data provided.
"""


def call_ai(prompt):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=30
        )
        if response.status_code == 200:
            return response.json().get("response", "[No response]")
        return f"[ERROR] Status {response.status_code}"
    except requests.exceptions.ConnectionError:
        return "[ERROR] Ollama not running. Start it first!"
    except Exception as e:
        return f"[ERROR] {e}"


def run_monitor():
    print("=" * 55)
    print("     DEMETER v0.2 - Environmental Monitor")
    print("=" * 55)
    print(f"Port: COM9 | Poll: {POLL_INTERVAL}s | AI cooldown: {AI_COOLDOWN}s")
    print("Press Ctrl+C to stop")
    print("=" * 55)

    init_database()

    ser = connect_arduino()
    if not ser:
        print("[FATAL] Cannot connect to Arduino. Check COM9.")
        sys.exit(1)

    last_status = None
    last_ai_time = 0
    first_reading = True
    error_count = 0

    try:
        while True:
            ts = datetime.now().strftime("%H:%M:%S")
            data = read_sensor_data(ser)

            if data is None:
                error_count += 1
                print(f"[{ts}] [WARN] Read failed ({error_count}/5)")
                if error_count >= 5:
                    print("[FATAL] Too many errors. Stopping.")
                    break
                time.sleep(POLL_INTERVAL)
                continue

            error_count = 0

            # Validate
            valid, err = validate_reading(
                data['temperature'], data['humidity'], data['soil_moisture']
            )
            if not valid:
                print(f"[{ts}] [INVALID] {err}")
                time.sleep(POLL_INTERVAL)
                continue

            # Analyze
            env = analyze_environment(
                data['temperature'], data['humidity'], data['soil_moisture']
            )

            # Display
            print(f"[{ts}] {env['temperature']:.1f}C ({env['temperature_status']}) | "
                  f"{env['humidity']:.1f}% ({env['humidity_status']}) | "
                  f"Soil: {env['soil_moisture']}% ({env['soil_status']}) | "
                  f"Overall: {env['overall_status']}")

            # Event-driven AI
            current_time = time.time()
            ai_triggered = False
            ai_response = None

            if first_reading:
                ai_triggered = True
                first_reading = False
                print(f"[{ts}] [AI] First reading analysis...")
            elif env['overall_status'] != last_status:
                if current_time - last_ai_time >= AI_COOLDOWN:
                    ai_triggered = True
                    print(f"[{ts}] [AI] Status changed: {last_status} -> {env['overall_status']}")
                else:
                    cooldown_left = int(AI_COOLDOWN - (current_time - last_ai_time))
                    print(f"[{ts}] [AI SKIP] Cooldown: {cooldown_left}s left")

            if ai_triggered:
                prompt = build_ai_prompt(env)
                ai_response = call_ai(prompt)
                last_ai_time = current_time
                print(f"[{ts}] [AI] {'=' * 40}")
                print(ai_response)
                print(f"[{ts}] [AI] {'=' * 40}")

            last_status = env['overall_status']

            # Save to database
            save_reading(
                data['temperature'], data['humidity'],
                data['soil_raw'], data['soil_moisture'],
                env['temperature_status'], env['humidity_status'],
                env['soil_status'], env['overall_status'],
                ai_triggered, ai_response
            )

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n[OK] Stopped by user.")
    finally:
        ser.close()
        print("[OK] Disconnected.")


if __name__ == "__main__":
    run_monitor()