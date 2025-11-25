@echo off
REM Run tests for Project A (Pre-Improvement)

setlocal enabledelayedexpansion

echo [TEST] Starting Project A Pre-Improvement Test Suite
echo [TEST] Timestamp: %date% %time%

REM Check if venv exists, if not create it
if not exist venv (
    echo [TEST] Virtual environment not found, running setup...
    call setup.sh
)

REM Activate venv
call venv\Scripts\activate.bat

REM Start server in background
echo [TEST] Starting web server on port 8000...
start "" /B python server\server.py 8000 src

REM Give server time to start
timeout /t 2 /nobreak

REM Run tests
echo [TEST] Running test suite...
python tests\test_pre_ui.py

REM Capture exit code
set TEST_EXIT_CODE=%ERRORLEVEL%

REM Kill server
echo [TEST] Stopping web server...
taskkill /F /FI "WINDOWTITLE eq Python*" >nul 2>&1

echo [TEST] Test suite completed with exit code: %TEST_EXIT_CODE%
echo [TEST] Results saved to results\results_pre.json
echo [TEST] Screenshots saved to screenshots\
echo [TEST] Logs saved to logs\test_pre.log

exit /b %TEST_EXIT_CODE%
