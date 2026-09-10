import sqlite3
from datetime import datetime

DB_FILE = "demeter_data.db"


def init_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            temperature REAL,
            humidity REAL,
            soil_raw INTEGER,
            soil_moisture INTEGER,
            temp_status TEXT,
            humidity_status TEXT,
            soil_status TEXT,
            overall_status TEXT,
            ai_triggered INTEGER DEFAULT 0,
            ai_response TEXT
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_time ON readings(timestamp)')
    conn.commit()
    conn.close()
    print("[OK] Database ready.")


def save_reading(temperature, humidity, soil_raw, soil_moisture,
                 temp_status, humidity_status, soil_status, overall_status,
                 ai_triggered=False, ai_response=None):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO readings 
        (timestamp, temperature, humidity, soil_raw, soil_moisture,
         temp_status, humidity_status, soil_status, overall_status,
         ai_triggered, ai_response)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (datetime.now().isoformat(), temperature, humidity, soil_raw,
          soil_moisture, temp_status, humidity_status, soil_status,
          overall_status, 1 if ai_triggered else 0, ai_response))
    conn.commit()
    conn.close()