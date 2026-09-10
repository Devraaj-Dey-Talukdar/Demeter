import serial
import json
import time
from config import SERIAL_PORT, SERIAL_BAUD, TIMEOUT


def connect_arduino():
    try:
        ser = serial.Serial(SERIAL_PORT, SERIAL_BAUD, timeout=TIMEOUT)
        print(f"[OK] Connected to Arduino on {SERIAL_PORT}")
        time.sleep(2)
        return ser
    except serial.SerialException as e:
        print(f"[ERROR] Could not open {SERIAL_PORT}: {e}")
        return None


def read_sensor_data(ser):
    try:
        raw_line = ser.readline().decode('utf-8').strip()
        if not raw_line:
            return None
        data = json.loads(raw_line)
        return {
            'temperature': float(data['temperature']),
            'humidity': float(data['humidity']),
            'soil_raw': int(data['soil_raw']),
            'soil_moisture': int(data['soil_moisture'])
        }
    except:
        return None