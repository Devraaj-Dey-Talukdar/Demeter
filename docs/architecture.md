# DEMETER architecture notes

## Runtime ownership

- `backend.monitor` is the only process that opens the Arduino serial port.
- `backend.app` is an HTTP API and serves the dashboard. It only reads SQLite.
- The monitor writes sensor rows before enqueueing optional AI work.
- The AI worker updates the response on the row that triggered it.
- The browser polls FastAPI; it never communicates with the Arduino directly.

## Process model

Run the monitor and API as two independent processes. Do not run two copies of the monitor against the same serial port.

```text
Process A: python -m backend.monitor
  Arduino -> serial_reader -> validator -> environment -> SQLite
                                              |
                                              +-> background AI worker -> Ollama
Process B: python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
  Browser <-> FastAPI <-> read-only SQLite connection
```

## Data contract

Arduino sends one JSON object per line at 9600 baud:

```json
{
  "temperature": 23.8,
  "humidity": 66.1,
  "soil_raw": 399,
  "soil_moisture": 17,
  "soil_condition": "DRYISH",
  "light_raw": 911,
  "light_index": 12,
  "light_condition": "DARK"
}
```

The numeric values above are illustrative examples of the expected schema, not live readings.

## Reliability decisions

- Serial read timeout is finite so a disconnected sensor cannot block the monitor indefinitely.
- Malformed and error JSON lines are discarded.
- Sensor range checks happen before persistence.
- AI calls run outside the sensor acquisition loop.
- The API opens short-lived read-only SQLite connections.
- The API infers Arduino freshness from the timestamp of the latest stored reading; it does not independently probe the serial port.
