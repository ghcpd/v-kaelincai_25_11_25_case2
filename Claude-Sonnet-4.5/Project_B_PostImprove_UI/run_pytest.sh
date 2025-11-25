#!/bin/bash
# Run pytest tests for Post-Improvement project

set -e

echo "========================================="
echo "Running Pytest Tests: Post-Improvement"
echo "========================================="

cd "$(dirname "$0")"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Run setup.sh first."
    exit 1
fi

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

echo ""
echo "Running unit tests with pytest..."
echo ""

# Run pytest with coverage
pytest tests/test_wizard_logic.py \
    -v \
    --tb=short \
    --cov=. \
    --cov-report=term-missing \
    --cov-report=html:htmlcov

PYTEST_EXIT_CODE=$?

echo ""
if [ $PYTEST_EXIT_CODE -eq 0 ]; then
    echo "✓ All pytest tests passed!"
    echo ""
    echo "Coverage report generated in htmlcov/index.html"
else
    echo "✗ Some tests failed (exit code: $PYTEST_EXIT_CODE)"
    exit $PYTEST_EXIT_CODE
fi

echo ""
echo "Test Summary:"
echo "  - Unit tests: PASSED"
echo "  - Coverage report: htmlcov/index.html"
echo ""
