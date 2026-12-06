import tempfile
import unittest
from pathlib import Path

from backend import database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_dir.name) / "test_demeter.db"
        database.init_database()

    def tearDown(self):
        database.DB_PATH = self.original_path
        self.temp_dir.cleanup()

    def test_save_and_update_ai_response(self):
        reading_id = database.save_reading(
            23.8, 66.1, 399, 17,
            "NORMAL", "HIGH", "DRYISH", "ELEVATED",
            True, None, 911, 12, "DARK",
        )
        self.assertIsInstance(reading_id, int)
        database.update_ai_response(reading_id, "Test analysis")

        import sqlite3
        with sqlite3.connect(database.DB_PATH) as conn:
            row = conn.execute(
                "SELECT temperature, light_index, ai_response, ai_completed_at FROM readings WHERE id = ?",
                (reading_id,),
            ).fetchone()

        self.assertEqual(row[:3], (23.8, 12, "Test analysis"))
        self.assertTrue(row[3])


    def test_migrates_legacy_v01_table(self):
        import sqlite3
        legacy_path = Path(self.temp_dir.name) / "legacy_v01.db"
        original_path = database.DB_PATH
        database.DB_PATH = legacy_path
        try:
            with sqlite3.connect(legacy_path) as conn:
                conn.execute("""
                    CREATE TABLE readings (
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
                conn.execute(
                    "INSERT INTO readings (timestamp, temperature) VALUES (?, ?)",
                    ("2026-01-01T12:00:00", 22.5),
                )
            database.init_database()
            with sqlite3.connect(legacy_path) as conn:
                names = {row[1] for row in conn.execute("PRAGMA table_info(readings)")}
                preserved = conn.execute(
                    "SELECT temperature FROM readings WHERE id = 1"
                ).fetchone()[0]
            self.assertTrue({"light_raw", "light_index", "light_status", "ai_completed_at"}.issubset(names))
            self.assertEqual(preserved, 22.5)
        finally:
            database.DB_PATH = original_path

    def test_database_initialization_is_idempotent(self):
        database.init_database()
        database.init_database()


if __name__ == "__main__":
    unittest.main()
