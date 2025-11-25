#!/bin/bash

# Project A - Pre-Improvement Setup Script

echo "=================================="
echo "Setting up Pre-Improvement Project"
echo "=================================="

# Create virtual environment
python -m venv venv

# Activate virtual environment
if [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

echo "Setup complete!"
