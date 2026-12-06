# DEMETER

### Environmental Monitoring and AI-Assisted Agricultural Intelligence System

Demeter is a modular, low-cost environmental monitoring prototype designed to collect and interpret sensor measurements relevant to agriculture and plant-growing environments. The current prototype combines an Arduino UNO sensor node, a Python processing pipeline, SQLite storage, a locally hosted AI analysis layer, and a browser-based dashboard.

> **Project status:** v0.2 prototype. The current firmware targets Arduino UNO R3. Migration to an ESP32-based device and field validation are planned development steps, not completed capabilities.

---

## Current capabilities

- Ambient temperature and relative humidity using a DHT11 module.
- Relative soil moisture index using a capacitive soil moisture sensor.
- Relative brightness index using an LDR module.
- Averaged sensor sampling and JSON serial communication.
- Python-side numeric/range validation and environmental classification.
- SQLite storage with automatic migration of older v0.1 databases.
- Optional local AI interpretation through Ollama and Gemma 3.
- FastAPI backend with read-only database access.
- AI Insights page with the latest Gemma report, sensor snapshot, report history, and pending/completed/failed counts.
- Background AI analysis triggered by the first valid reading, overall-status changes after a cooldown, and a configurable periodic interval.
- Browser dashboard with automatic refresh, history charts, CSV export, and sensor health indicators.

### Measurement limitations

- The Demeter Soil Moisture Index (DSMI) is a prototype-specific relative index. It is not a universal volumetric water content measurement.
- The Demeter Light Index is a relative brightness index from an LDR. It is not lux, PAR, or PPFD.
- The current hardware does not measure pH or NPK. These are potential future sensor modules and must not be interpreted as existing features.
- AI output is an interpretation of the supplied measurements, not a laboratory soil report or agronomic diagnosis.

---

## System architecture

```mermaid
flowchart TD
    subgraph HW["Hardware / Firmware"]
        DHT["DHT11<br/>Temperature + humidity"]
        SOIL["Capacitive soil sensor<br/>Analog A0"]
        LDR["LDR module<br/>Analog A1"]
        UNO["Arduino UNO R3<br/>Sensor sampling + calibration"]
        DHT --> UNO
        SOIL --> UNO
        LDR --> UNO
    end

    UNO -->|"USB serial · 9600 baud · JSON"| SERIAL["backend/serial_reader.py"]

    subgraph PY["Python monitoring backend"]
        SERIAL --> VALID["backend/validator.py"]
        VALID --> ENV["backend/environment.py<br/>Deterministic classifications"]
        ENV --> MON["backend/monitor.py"]
        MON --> DB[("SQLite database")]
        MON --> Q["Background AI worker"]
        Q --> AI["backend/ai_engine.py"]
        AI --> OLLAMA["Ollama · Gemma 3"]
        OLLAMA --> Q
        Q --> DB
    end

    DB -->|"Read-only queries"| API["backend/app.py<br/>FastAPI"]
    API --> WEB["dashboard/index.html"]
    WEB -->|"HTTP polling · every 5 seconds"| API
```

### Data flow

1. The Arduino samples the connected sensors and emits one JSON record over USB serial.
2. `serial_reader.py` decodes the JSON payload.
3. `validator.py` rejects missing, non-finite, or out-of-range measurements.
4. `environment.py` assigns the current deterministic classifications.
5. `monitor.py` saves valid readings to SQLite immediately.
6. When an AI event is triggered, a background worker sends the prompt to Ollama. Its response is attached to the corresponding database record.
7. FastAPI reads the database without opening the serial port.
8. The AI Insights page reads stored reports from `/api/ai/insights`; it never starts model inference from a dashboard request.
8. The dashboard requests current status, recent readings, health, and history independently of the monitor process.

**Serial ownership:** Only `backend.monitor` opens the Arduino serial port. The API never opens COM ports.

---

## Repository structure

```text
Demeter/
├── backend/
│   ├── __init__.py
│   ├── app.py
│   ├── ai_engine.py
│   ├── config.py
│   ├── database.py
│   ├── environment.py
│   ├── monitor.py
│   ├── serial_reader.py
│   ├── validator.py
│   └── data/
│       └── .gitkeep
│
├── dashboard/
│   └── index.html
│
├── firmware/
│   └── arduino_uno/
│       └── demeter_v02/
│           └── demeter_v02.ino
│
├── tests/
│   ├── test_database.py
│   ├── test_environment.py
│   └── test_validator.py
│
├── docs/
│   ├── architecture.md
│   ├── calibration.md
│   └── hardware_connections.md
│
├── .env.example
├── .gitignore
├── requirements.txt
├── start_demeter.bat
└── README.md
```

The SQLite database, virtual environment, Git internals, and local secrets are intentionally excluded from the source archive/repository.

---

## Hardware

### Current prototype

- Arduino UNO R3
- DHT11 temperature and humidity module
- Capacitive soil moisture sensor
- LDR module

### Connections

| Component | Pin | Arduino UNO |
|---|---|---|
| DHT11 module | VCC / `+` | 5V |
| DHT11 module | DATA / `S` | D2 |
| DHT11 module | GND / `-` | GND |
| Capacitive soil sensor | VCC | 5V |
| Capacitive soil sensor | GND | GND |
| Capacitive soil sensor | AOUT | A0 |
| LDR module | VCC | 5V |
| LDR module | GND | GND |
| LDR module | AO | A1 |
| LDR module | DO | Not connected |

The current DHT11 is a 3-pin module. Confirm the markings on the specific module before connecting power; pin order can vary between module manufacturers.

More detail: [`docs/hardware_connections.md`](docs/hardware_connections.md)

---

## AI Insights behavior

The AI Insights page reads completed reports from `GET /api/ai/insights`. The API is read-only and does not invoke Ollama. Each report is linked to the exact sensor reading that triggered it, and the database stores a separate AI completion timestamp.

The monitor queues AI work in a background thread after the first valid reading, when the overall deterministic status changes (subject to the cooldown), and periodically. Configure the cadence in `.env`:

```env
DEMETER_AI_COOLDOWN=60
DEMETER_AI_ANALYSIS_INTERVAL=300
```

The interval is in seconds; the default periodic interval is five minutes. Sensor readings continue to be persisted even if Ollama is unavailable or slow.

## Software requirements

- Python 3.10 or later
- Arduino IDE
- Arduino DHT sensor library
- Ollama (optional, for local AI interpretation)
- Gemma 3 model (optional)

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Devraaj-Dey-Talukdar/Demeter.git
cd Demeter
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure the serial port

Copy `.env.example` to `.env` and update `DEMETER_SERIAL_PORT` to match the port shown in Arduino IDE. The application loads this file automatically.

For example:

```env
DEMETER_SERIAL_PORT=COM7
```

The default is COM7. The API and monitor read the same configuration.

### 5. Upload firmware

Open:

`firmware/arduino_uno/demeter_v02/demeter_v02.ino`

Select the correct Arduino UNO board and port in Arduino IDE, then upload the sketch.

Close Arduino IDE Serial Monitor before starting the Python monitor because only one process can normally own the serial port at a time.

### 6. Start Demeter

On Windows, double-click `start_demeter.bat`.

Or open two terminals from the project root.

Terminal 1 — sensor monitor:

```bash
python -m backend.monitor
```

Terminal 2 — dashboard API:

```bash
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Open the dashboard:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

The monitor and API must remain running in separate processes. The dashboard refreshes its data automatically; it does not need to open the Arduino serial port.

---

## Ollama / AI setup (optional)

Install Ollama, then pull the model configured in `.env`:

```bash
ollama pull gemma3:4b
```

Start Ollama before expecting AI analysis. Sensor collection and database storage continue even if Ollama is unavailable; AI analysis is handled by a background worker and its errors are reported separately.

---

## API endpoints

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | API service health |
| `GET /api/status` | Backend, database, Arduino freshness, and Ollama status |
| `GET /api/readings/latest` | Latest valid reading |
| `GET /api/readings/recent?limit=20` | Recent sensor records |
| `GET /api/readings/history?range=24h` | Historical readings |
| `GET /api/analytics?range=24h` | Aggregated sensor statistics and chart series |
| `GET /api/ai/latest` | Most recent stored AI response |
| `GET /api/device/health` | DHT11, soil sensor, LDR, database and freshness checks |

Supported history ranges: `1h`, `6h`, `24h`, `7d`.

---

## Database and existing data

The database is created automatically at:

`backend/data/demeter_data.db`

Older v0.1 databases are migrated when `backend.monitor` starts. The migration adds the v0.2 light columns without deleting the existing readings.

If you have an existing database in the old project-root location, stop the monitor and API, make a backup, then copy it to `backend/data/demeter_data.db` before the first run. Do not commit the database to GitHub; it is ignored by `.gitignore`.

---

## Tests

From the project root:

```bash
python -m unittest discover -s tests -v
```

The tests cover deterministic classifications, sensor validation, and database persistence/migration. They do not require an Arduino or an Ollama model.

---

## Development roadmap

- Improve prototype sensor calibration and repeatability.
- Validate the current system with field data.
- Develop an ESP32-based hardware revision.
- Evaluate additional sensing modules such as pH and nutrient-related sensors.
- Expand farmer testing and refine usability based on field feedback.

Future capabilities are development goals and are not represented as current prototype measurements.

---

## License

No open-source license has been selected yet. Until a license is added, the repository remains subject to the default copyright rules.
