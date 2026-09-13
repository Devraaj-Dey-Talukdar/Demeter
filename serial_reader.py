import serial
import json
import time

from config import SERIAL_PORT, SERIAL_BAUD, TIMEOUT


def connect_arduino():
    try:
        ser = serial.Serial(
            SERIAL_PORT,
            SERIAL_BAUD,
            timeout=TIMEOUT
        )

        print(f"[OK] Connected to Arduino on {SERIAL_PORT}")

        # Arduino usually resets when serial connection opens
        time.sleep(2)

        # Clear old/incomplete serial data
        ser.reset_input_buffer()

        return ser

    except serial.SerialException as e:
        print(f"[ERROR] Could not open {SERIAL_PORT}: {e}")
        return None


def read_sensor_data(ser):
    try:
        raw_line = ser.readline().decode("utf-8", errors="replace").strip()

        if not raw_line:
            return None

        print(f"[DEBUG] Arduino sent: {raw_line}")

        data = json.loads(raw_line)

        return {
            "temperature": float(data["temperature"]),
            "humidity": float(data["humidity"]),

            "soil_raw": int(data["soil_raw"]),
            "soil_moisture": int(data["soil_moisture"]),
            "soil_condition": str(
                data.get("soil_condition", "UNKNOWN")
            ),

            "light_raw": int(data["light_raw"]),
            "light_index": int(data["light_index"]),
            "light_condition": str(
                data.get("light_condition", "UNKNOWN")
            )
        }

    except json.JSONDecodeError as e:
        print(f"[DEBUG] Invalid JSON: {e}")
        return None

    except KeyError as e:
        print(f"[DEBUG] Missing Arduino field: {e}")
        return None

    except ValueError as e:
        print(f"[DEBUG] Invalid sensor value: {e}")
        return None

    except Exception as e:
        print(f"[DEBUG] Serial reader error: {e}")
        return None