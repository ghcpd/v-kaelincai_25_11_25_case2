@echo off
set PRE_PORT=5001
start /B python server/server.py
timeout /t 1 >nul
set PRE_URL=http://localhost:%PRE_PORT%
set NET_LATENCY_MS=%1
echo Running tests against %PRE_URL%
.venv\Scripts\python.exe -m pytest -q
