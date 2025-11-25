@echo off
set POST_PORT=5002
start /B python server/server.py
timeout /t 1 >nul
set POST_URL=http://localhost:%POST_PORT%
echo Running tests (post-improvement) against %POST_URL%
.venv\Scripts\python.exe -m pytest -q
