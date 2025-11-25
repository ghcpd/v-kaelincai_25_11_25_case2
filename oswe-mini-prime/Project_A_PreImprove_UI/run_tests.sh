#!/usr/bin/env bash
set -e
ROOT=$(cd "$(dirname "$0")" && pwd)
VENV_DIR="$ROOT/.venv"
LATENCY=0
REPEAT=1

# parse args
while [[ "$#" -gt 0 ]]; do
  case $1 in
    --latency) LATENCY="$2"; shift 2;;
    --repeat) REPEAT="$2"; shift 2;;
    *) shift;;
  esac
done

# Create venv if not exists
if [ ! -d "$VENV_DIR" ]; then
  python -m venv "$VENV_DIR"
fi

# Activate venv
source "$VENV_DIR/bin/activate"

pip install -U pip
pip install -r "$ROOT/requirements.txt"
python -m playwright install || true

# copy shared test data into project
cp ../test_data.json "$ROOT/data/test_data.json"

# Start server
python "$ROOT/server/server.py" --port 5000 --latency $LATENCY > "$ROOT/logs/server_log.txt" 2>&1 &
SERVER_PID=$!
sleep 1

# Prepare results output
mkdir -p "$ROOT/results" "$ROOT/screenshots" "$ROOT/logs"

n=0
while [ $n -lt $REPEAT ]; do
  echo "Run $((n+1))/$REPEAT..."
  pytest -q "$ROOT/tests/test_pre_ui.py" | tee "$ROOT/logs/test_run.txt" || true
  n=$((n+1))
done

# Move aggregated test result to project logs
if [ -f "$ROOT/tests/results/results_pre.json" ]; then
  cp "$ROOT/tests/results/results_pre.json" "$ROOT/results/results_pre.json"
fi

kill $SERVER_PID || true

echo "Done. Results: $ROOT/results/results_pre.json"
