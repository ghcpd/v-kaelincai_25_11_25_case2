#!/usr/bin/env bash
set -euo pipefail

# Quick run script for Project A (pre-change)
ROOT_DIR=$(cd "$(dirname "$0")" && pwd)
python -m venv "$ROOT_DIR/.venv"
source "$ROOT_DIR/.venv/bin/activate" || true
pip install -r "$ROOT_DIR/requirements.txt"

# run pytest
pytest -q
