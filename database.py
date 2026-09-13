import sqlite3

from datetime import datetime


DB_FILE = "demeter_data.db"


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def init_database():

    conn = sqlite3.connect(DB_FILE)

    cursor = conn.cursor()

    # --------------------------------------------------------
    # Create the original readings table if it does not exist
    # --------------------------------------------------------

    cursor.execute("""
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
    """)

    # --------------------------------------------------------
    # Add v0.2 light columns if they do not already exist
    #
    # This preserves all existing v0.1 records.
    # --------------------------------------------------------

    cursor.execute("PRAGMA table_info(readings)")

    existing_columns = {
        column[1]
        for column in cursor.fetchall()
    }

    if "light_raw" not in existing_columns:
        cursor.execute("""
            ALTER TABLE readings
            ADD COLUMN light_raw INTEGER
        """)

    if "light_index" not in existing_columns:
        cursor.execute("""
            ALTER TABLE readings
            ADD COLUMN light_index INTEGER
        """)

    if "light_status" not in existing_columns:
        cursor.execute("""
            ALTER TABLE readings
            ADD COLUMN light_status TEXT
        """)

    # --------------------------------------------------------
    # Index for timestamp-based queries
    # --------------------------------------------------------

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_time
        ON readings(timestamp)
    """)

    conn.commit()

    conn.close()

    print("[OK] Database ready.")


# ============================================================
# SAVE READING
# ============================================================

def save_reading(
    temperature,
    humidity,
    soil_raw,
    soil_moisture,

    temp_status,
    humidity_status,
    soil_status,
    overall_status,

    ai_triggered=False,
    ai_response=None,

    light_raw=None,
    light_index=None,
    light_status=None
):

    conn = sqlite3.connect(DB_FILE)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO readings
        (
            timestamp,
            temperature,
            humidity,
            soil_raw,
            soil_moisture,

            temp_status,
            humidity_status,
            soil_status,
            overall_status,

            ai_triggered,
            ai_response,

            light_raw,
            light_index,
            light_status
        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().isoformat(),

        temperature,
        humidity,

        soil_raw,
        soil_moisture,

        temp_status,
        humidity_status,
        soil_status,
        overall_status,

        1 if ai_triggered else 0,
        ai_response,

        light_raw,
        light_index,
        light_status
    ))

    conn.commit()

    conn.close()