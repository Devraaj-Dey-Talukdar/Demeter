# Changelog

## v0.2.1 — AI Insights dashboard

- Activated the AI Insights navigation page.
- Added `/api/ai/insights` for latest and historical AI reports, model availability, and pending/completed/failed counts.
- Added an `ai_completed_at` database migration so report completion time is distinct from sensor capture time.
- Added a configurable periodic AI analysis interval (default: 300 seconds), while retaining first-reading and overall-status-change triggers.
- Rendered model output as escaped plain text to prevent HTML/script injection in the dashboard.
- Documented the AI report lifecycle and analysis interval configuration.

## v0.2 — Repository restructuring

- Preserved the Arduino UNO v0.2 firmware and existing empirical sensor calibration.
- Organised firmware, backend, dashboard, tests, and documentation into separate directories.
- Centralised configuration and added `.env` loading.
- Added FastAPI and Uvicorn to the dependency list.
- Added finite serial timeouts and clearer handling of malformed/error JSON.
- Expanded validation to cover soil ADC and LDR ranges.
- Kept the v0.1-to-v0.2 SQLite schema migration and made database paths independent of the terminal's working directory.
- Moved Ollama analysis to a background worker so sensor persistence is not blocked by AI latency.
- Added LDR cards, charts, health status, telemetry columns, and CSV fields to the dashboard.
- Added unit tests and API smoke-test coverage.
- Added a Windows launcher for starting the monitor and API as separate processes.

This restructuring does not claim that ESP32 hardware, pH sensing, NPK measurement, or farmer field trials are already implemented.
