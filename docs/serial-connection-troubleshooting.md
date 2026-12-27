# Serial connection troubleshooting

This guide covers the Arduino UNO serial link used by the current Demeter v0.2 prototype.

## Before starting

- Confirm the Arduino UNO is connected by USB and appears in the operating system's device list.
- Select the same serial port in `.env` using `DEMETER_SERIAL_PORT`.
- Close Arduino IDE Serial Monitor and Serial Plotter before starting the Python monitor.
- Start only one Demeter monitor process. The monitor is the sole owner of the serial connection; the FastAPI process reads stored data and must not open the port.
- Confirm the board is running the matching `firmware/arduino_uno/demeter_v02/demeter_v02.ino` sketch.

## Common symptoms

| Symptom | Checks |
|---|---|
| Port not found | Reconnect the board, inspect the device list, and update `DEMETER_SERIAL_PORT`. |
| Port is busy or access denied | Close Serial Monitor, Serial Plotter and any other process using the port. Stop duplicate monitor processes. |
| No readings arrive | Check USB data cable, selected board/port, uploaded sketch and baud rate. |
| JSON decode or parse errors | Confirm the expected firmware is running and inspect the serial output for non-JSON diagnostic text. |
| Readings are rejected | Review the validator message and compare the raw values with the configured sensor ranges. Do not widen ranges just to silence errors. |
| API is healthy but readings are stale | Check the monitor terminal separately; API health does not prove the Arduino serial stream is active. |

## Startup sequence

1. Connect the Arduino and identify its serial port.
2. Set `DEMETER_SERIAL_PORT` in the local `.env` file.
3. Close any serial terminal that may hold the port.
4. Start the monitor from the repository root:

   ```bash
   python -m backend.monitor
   ```

5. In a second terminal, start the API:

   ```bash
   python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
   ```

6. Check `GET /api/status` and `GET /api/readings/latest` to distinguish API availability from fresh sensor data.

## Safe diagnostic handling

- Do not publish raw logs containing local usernames, private file paths or unrelated device identifiers.
- Do not commit `.env`, database files or hardware-specific secrets.
- Preserve rejected readings and their validation reasons during diagnosis.
- Record firmware version, board, port name and the time of the failure when reporting a reproducible issue.

## Scope

These steps apply to the current Arduino UNO serial prototype. They do not describe the planned ESP32/BLE architecture and do not imply that the prototype is validated for field deployment.
