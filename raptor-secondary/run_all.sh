#!/usr/bin/env bash
set -euo pipefail
VENV_DIR=${VENV_DIR:-venv}
if [ ! -d "$VENV_DIR" ]; then
  echo "[run_all] Creating venv..."
  python -m venv "$VENV_DIR"
fi
# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt
python run_all.py
