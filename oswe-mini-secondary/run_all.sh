#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$ROOT_DIR/results"

echo "=== Running Project A (pre-change) tests ==="
pushd "$ROOT_DIR/Project_A_PreChange" >/dev/null
./setup.sh || true
./run_tests.sh | tee "$ROOT_DIR/Project_A_PreChange/logs/log_pre.txt"
popd >/dev/null

cp Project_A_PreChange/results/results_pre.json "$ROOT_DIR/results/results_pre.json" || true

echo "=== Running Project B (post-change) tests ==="
pushd "$ROOT_DIR/Project_B_PostChange" >/dev/null
./setup.sh || true
./run_tests.sh | tee "$ROOT_DIR/Project_B_PostChange/logs/log_post.txt"
popd >/dev/null

cp Project_B_PostChange/results/results_post.json "$ROOT_DIR/results/results_post.json" || true

echo "=== Generating comparison report ==="
python "$ROOT_DIR/scripts/generate_report.py"

echo "All done. Results stored in $ROOT_DIR/results"
