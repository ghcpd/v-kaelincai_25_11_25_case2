#!/bin/bash

# Project B - Post-Improvement Test Runner

echo "=================================="
echo "Running Post-Improvement Tests"
echo "=================================="

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

# Activate virtual environment
if [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
elif [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found. Run setup.sh first."
    exit 1
fi

# Start server in background
echo "Starting server..."
python server/server.py > logs/server.log 2>&1 &
SERVER_PID=$!
echo "Server PID: $SERVER_PID"

# Wait for server to be ready
echo "Waiting for server to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:5001/health > /dev/null; then
        echo "Server is ready!"
        break
    fi
    sleep 1
done

# Create directories
mkdir -p screenshots logs results

# Run tests
echo "Running tests..."
python tests/test_post_ui.py ../test_data.json 2>&1 | tee logs/test_output.log

# Stop server
echo "Stopping server..."
kill $SERVER_PID 2>/dev/null || true

echo "=================================="
echo "Tests complete!"
echo "Results: results/results_post.json"
echo "Screenshots: screenshots/"
echo "Logs: logs/"
echo "=================================="
