"""Arduino USB-serial connection and JSON decoding."""
import json
import time

import serial

from .config import SERIAL_PORT, SERIAL_BAUD, SERIAL_TIMEOUT


def connect_arduino():
    try:
        connection = serial.Serial(
            SERIAL_PORT,
            SERIAL_BAUD,
            timeout=SERIAL_TIMEOUT,
        )
        print(f"[OK] Connected to Arduino on {SERIAL_PORT} @ {SERIAL_BAUD}")
        # The UNO resets when its serial connection is opened.
        time.sleep(2)
        connection.reset_input_buffer()
        return connection
    except serial.SerialException as exc:
        print(f"[ERROR] Could not open {SERIAL_PORT}: {exc}")
        return None


def read_sensor_data(connection):
    """Read one JSON line. Return None for timeout or malformed/error records."""
    try:
        raw_line = connection.readline().decode("utf-8", errors="replace").strip()
        if not raw_line:
            return None

        data = json.loads(raw_line)
        if not isinstance(data, dict):
            print("[WARN] Arduino payload is not a JSON object.")
            return None

        if data.get("error"):
            print(f"[SENSOR ERROR] {data['error']}")
            return None

        required = (
            "temperature", "humidity", "soil_raw", "soil_moisture",
            "light_raw", "light_index",
        )
        missing = [field for field in required if field not in data]
        if missing:
            print(f"[WARN] Arduino JSON missing fields: {', '.join(missing)}")
            return None

        try:
            result = {
                "temperature": float(data["temperature"]),
                "humidity": float(data["humidity"]),
                "soil_raw": int(data["soil_raw"]),
                "soil_moisture": int(data["soil_moisture"]),
                "soil_condition": str(data.get("soil_condition", "UNKNOWN")),
                "light_raw": int(data["light_raw"]),
                "light_index": int(data["light_index"]),
                "light_condition": str(data.get("light_condition", "UNKNOWN")),
            }
        except (TypeError, ValueError) as exc:
            print(f"[WARN] Invalid numeric value in Arduino JSON: {exc}")
            return None

        return result

    except json.JSONDecodeError as exc:
        print(f"[WARN] Ignoring non-JSON serial line: {exc}")
        return None
    except (serial.SerialException, OSError) as exc:
        print(f"[ERROR] Serial communication failed: {exc}")
        return None
