@echo off
setlocal
pushd "%~dp0"

set "PYTHON=python"
if exist ".venv\Scripts\python.exe" set "PYTHON=%CD%\.venv\Scripts\python.exe"

echo Starting DEMETER sensor monitor and dashboard API...
echo Arduino serial port is configured in .env (default COM7).
echo.

start "DEMETER - Sensor Monitor" "%PYTHON%" -m backend.monitor
start "DEMETER - Dashboard API" "%PYTHON%" -m uvicorn backend.app:app --host 127.0.0.1 --port 8000

echo Two separate process windows have been opened.
echo Dashboard: http://127.0.0.1:8000
echo API docs:  http://127.0.0.1:8000/docs
popd
endlocal
