#!/usr/bin/env bash
set -euo pipefail
VENV_DIR=${VENV_DIR:-venv}
python -m venv "$VENV_DIR"
# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt
