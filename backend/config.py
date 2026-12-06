"""Central configuration for the DEMETER monitoring system."""
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent
load_dotenv(PROJECT_DIR / ".env")
DATA_DIR = BACKEND_DIR / "data"

SERIAL_PORT = os.getenv("DEMETER_SERIAL_PORT", "COM7")
SERIAL_BAUD = int(os.getenv("DEMETER_SERIAL_BAUD", "9600"))
SERIAL_TIMEOUT = float(os.getenv("DEMETER_SERIAL_TIMEOUT", "2.5"))

DB_PATH = Path(os.getenv("DEMETER_DB", str(DATA_DIR / "demeter_data.db"))).expanduser()
if not DB_PATH.is_absolute():
    DB_PATH = (PROJECT_DIR / DB_PATH).resolve()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_URL = os.getenv("OLLAMA_URL", f"{OLLAMA_BASE_URL.rstrip('/')}/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")
OLLAMA_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT", "180"))

# Arduino emits a new JSON record approximately every two seconds.
POLL_INTERVAL = float(os.getenv("DEMETER_POLL_INTERVAL", "2"))
AI_COOLDOWN = float(os.getenv("DEMETER_AI_COOLDOWN", "60"))
AI_ANALYSIS_INTERVAL = float(os.getenv("DEMETER_AI_ANALYSIS_INTERVAL", "300"))

VALID_TEMP_MIN = -40.0
VALID_TEMP_MAX = 80.0
VALID_HUMIDITY_MIN = 0.0
VALID_HUMIDITY_MAX = 100.0
VALID_SOIL_MIN = 0.0
VALID_SOIL_MAX = 100.0
VALID_ADC_MIN = 0
VALID_ADC_MAX = 1023
VALID_LIGHT_MIN = 0
VALID_LIGHT_MAX = 100

DASHBOARD_POLL_SECONDS = int(os.getenv("DEMETER_DASHBOARD_POLL_SECONDS", "5"))
STALE_SECONDS = int(os.getenv("DEMETER_STALE_SECONDS", "20"))
