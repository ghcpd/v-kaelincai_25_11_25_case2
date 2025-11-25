#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")" && pwd)
python -m venv "$ROOT_DIR/.venv"
source "$ROOT_DIR/.venv/bin/activate" || true
pip install -r "$ROOT_DIR/requirements.txt"

echo "Project A virtualenv and dependencies installed. Use ./run_tests.sh to run tests."
