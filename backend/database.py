"""SQLite persistence for DEMETER sensor readings.

Each operation opens its own short-lived connection. This keeps the writer
(monitor.py) and read-only dashboard API independent.
"""
import sqlite3
from datetime import datetime
from pathlib import Path

from .config import DB_PATH


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Create the readings table and add v0.2 columns to older databases."""
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                temperature REAL,
                humidity REAL,
                soil_raw INTEGER,
                soil_moisture INTEGER,
                temp_status TEXT,
                humidity_status TEXT,
                soil_status TEXT,
                overall_status TEXT,
                ai_triggered INTEGER DEFAULT 0,
                ai_response TEXT,
                light_raw INTEGER,
                light_index INTEGER,
                light_status TEXT,
                ai_completed_at TEXT
            )
        """)

        existing = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(readings)")
        }
        migrations = {
            "light_raw": "INTEGER",
            "light_index": "INTEGER",
            "light_status": "TEXT",
            "ai_completed_at": "TEXT",
        }
        for name, sql_type in migrations.items():
            if name not in existing:
                conn.execute(f"ALTER TABLE readings ADD COLUMN {name} {sql_type}")

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_readings_timestamp ON readings(timestamp)"
        )
    print(f"[OK] Database ready: {DB_PATH}")


def save_reading(
    temperature, humidity, soil_raw, soil_moisture,
    temp_status, humidity_status, soil_status, overall_status,
    ai_triggered=False, ai_response=None,
    light_raw=None, light_index=None, light_status=None,
):
    """Persist one validated sensor sample and return its row ID."""
    with _connect() as conn:
        cursor = conn.execute("""
            INSERT INTO readings (
                timestamp, temperature, humidity, soil_raw, soil_moisture,
                temp_status, humidity_status, soil_status, overall_status,
                ai_triggered, ai_response, light_raw, light_index, light_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().astimezone().isoformat(timespec="seconds"),
            temperature, humidity, soil_raw, soil_moisture,
            temp_status, humidity_status, soil_status, overall_status,
            int(bool(ai_triggered)), ai_response,
            light_raw, light_index, light_status,
        ))
        return cursor.lastrowid


def update_ai_response(reading_id, response):
    """Attach an asynchronous AI result to the sensor row that triggered it."""
    with _connect() as conn:
        completed_at = datetime.now().astimezone().isoformat(timespec="seconds")
        conn.execute(
            "UPDATE readings SET ai_response = ?, ai_completed_at = ? WHERE id = ?",
            (response, completed_at, reading_id),
        )


def update_ai_triggered(reading_id, triggered):
    with _connect() as conn:
        conn.execute(
            "UPDATE readings SET ai_triggered = ? WHERE id = ?",
            (int(bool(triggered)), reading_id),
        )
