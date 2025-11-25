#!/bin/bash
# Master pytest runner for both projects

set -e

echo "========================================="
echo "Running Pytest Tests: Both Projects"
echo "========================================="
echo ""

# Test Pre-Improvement Project
echo "Testing Project A (Pre-Improvement)..."
cd Project_A_PreImprove_UI

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    bash setup.sh
fi

bash run_pytest.sh

cd ..

echo ""
echo "========================================="
echo ""

# Test Post-Improvement Project
echo "Testing Project B (Post-Improvement)..."
cd Project_B_PostImprove_UI

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    bash setup.sh
fi

bash run_pytest.sh

cd ..

echo ""
echo "========================================="
echo "All pytest tests passed!"
echo "========================================="
echo ""
echo "Coverage reports:"
echo "  Pre-improvement:  Project_A_PreImprove_UI/htmlcov/index.html"
echo "  Post-improvement: Project_B_PostImprove_UI/htmlcov/index.html"
echo ""
