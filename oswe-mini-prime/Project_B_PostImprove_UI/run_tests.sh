#!/usr/bin/env bash
set -e
ROOT=$(cd "$(dirname "$0")" && pwd)
VENV_DIR="$ROOT/.venv"
LATENCY=0
REPEAT=1

while [[ "$#" -gt 0 ]]; do
  case $1 in
    --latency) LATENCY="$2"; shift 2;;
    --repeat) REPEAT="$2"; shift 2;;
    *) shift;;
  esac
done

if [ ! -d "$VENV_DIR" ]; then
  python -m venv "$VENV_DIR"
fi
source "$VENV_DIR/bin/activate"

pip install -U pip
pip install -r "$ROOT/requirements.txt"
python -m playwright install || true

cp ../test_data.json "$ROOT/data/test_data.json"

python "$ROOT/server/server.py" --port 5001 --latency $LATENCY > "$ROOT/logs/server_log.txt" 2>&1 &
SERVER_PID=$!
sleep 1

mkdir -p "$ROOT/results" "$ROOT/screenshots" "$ROOT/logs"

n=0
while [ $n -lt $REPEAT ]; do
  echo "Run $((n+1))/$REPEAT..."
  pytest -q "$ROOT/tests/test_post_ui.py" | tee "$ROOT/logs/test_run.txt" || true
  n=$((n+1))
done

if [ -f "$ROOT/tests/results/results_post.json" ]; then
  cp "$ROOT/tests/results/results_post.json" "$ROOT/results/results_post.json"
fi

kill $SERVER_PID || true

echo "Done. Results: $ROOT/results/results_post.json"
