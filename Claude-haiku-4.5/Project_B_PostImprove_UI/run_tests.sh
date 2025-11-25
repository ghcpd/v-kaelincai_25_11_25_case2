@echo off
REM Run tests for Project B (Post-Improvement)

setlocal enabledelayedexpansion

echo [TEST] Starting Project B Post-Improvement Test Suite
echo [TEST] Timestamp: %date% %time%

REM Check if venv exists, if not create it
if not exist venv (
    echo [TEST] Virtual environment not found, running setup...
    call setup.sh
)

REM Activate venv
call venv\Scripts\activate.bat

REM Start server in background on different port
echo [TEST] Starting web server on port 8001...
start "" /B python server\server.py 8001 src

REM Give server time to start
timeout /t 2 /nobreak

REM Run tests
echo [TEST] Running test suite...
python tests\test_post_ui.py

REM Capture exit code
set TEST_EXIT_CODE=%ERRORLEVEL%

REM Kill server
echo [TEST] Stopping web server...
taskkill /F /FI "WINDOWTITLE eq Python*" >nul 2>&1

echo [TEST] Test suite completed with exit code: %TEST_EXIT_CODE%
echo [TEST] Results saved to results\results_post.json
echo [TEST] Screenshots saved to screenshots\
echo [TEST] Logs saved to logs\test_post.log

exit /b %TEST_EXIT_CODE%
