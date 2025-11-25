#!/bin/bash

# Verification script to check if everything is set up correctly

echo "=================================="
echo "Environment Verification Script"
echo "=================================="
echo ""

# Check Python
echo "Checking Python..."
if command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version 2>&1)
    echo "✓ Python found: $PYTHON_VERSION"
else
    echo "✗ Python not found. Please install Python 3.8+"
    exit 1
fi

# Check pip
echo "Checking pip..."
if command -v pip &> /dev/null; then
    PIP_VERSION=$(pip --version 2>&1 | head -n1)
    echo "✓ pip found: $PIP_VERSION"
else
    echo "✗ pip not found. Please install pip"
    exit 1
fi

# Check curl
echo "Checking curl..."
if command -v curl &> /dev/null; then
    echo "✓ curl found"
else
    echo "✗ curl not found. Please install curl"
    exit 1
fi

# Check bash
echo "Checking bash..."
if [ -n "$BASH_VERSION" ]; then
    echo "✓ Bash version: $BASH_VERSION"
else
    echo "⚠ Not running in bash"
fi

echo ""
echo "=================================="
echo "Project Structure Verification"
echo "=================================="
echo ""

# Check test data
if [ -f "test_data.json" ]; then
    echo "✓ test_data.json found"
else
    echo "✗ test_data.json missing"
fi

# Check projects
if [ -d "Project_A_PreImprove_UI" ]; then
    echo "✓ Project_A_PreImprove_UI found"
else
    echo "✗ Project_A_PreImprove_UI missing"
fi

if [ -d "Project_B_PostImprove_UI" ]; then
    echo "✓ Project_B_PostImprove_UI found"
else
    echo "✗ Project_B_PostImprove_UI missing"
fi

# Check scripts
if [ -f "run_all.sh" ]; then
    echo "✓ run_all.sh found"
else
    echo "✗ run_all.sh missing"
fi

if [ -f "generate_report.py" ]; then
    echo "✓ generate_report.py found"
else
    echo "✗ generate_report.py missing"
fi

echo ""
echo "=================================="
echo "Verification Complete"
echo "=================================="
echo ""
echo "Ready to run: bash run_all.sh"
echo ""
