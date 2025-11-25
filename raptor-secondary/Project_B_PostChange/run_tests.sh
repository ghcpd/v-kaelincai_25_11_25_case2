#!/usr/bin/env bash
set -euo pipefail
VENV_DIR=${VENV_DIR:-venv}
if [ ! -d "$VENV_DIR" ]; then
  echo "[run_tests] Creating venv..."
  python -m venv "$VENV_DIR"
fi
# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt
python -m pytest tests/test_post_change.py
