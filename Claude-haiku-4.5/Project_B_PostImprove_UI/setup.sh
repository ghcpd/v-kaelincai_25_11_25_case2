@echo off
REM Setup script for Project B (Post-Improvement)

echo [SETUP] Creating Python virtual environment...
python -m venv venv

echo [SETUP] Activating virtual environment...
call venv\Scripts\activate.bat

echo [SETUP] Installing Python dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo [SETUP] Installing Playwright browsers...
playwright install

echo [SETUP] Setup complete!
echo [SETUP] To run tests, execute: run_tests.bat
