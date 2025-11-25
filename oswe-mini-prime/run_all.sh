#!/usr/bin/env bash
set -e
ROOT_DIR=$(pwd)

# Run Pre-Improvement tests
echo "Running Project A (Pre-Improvement) tests..."
cd "$ROOT_DIR/Project_A_PreImprove_UI"
./run_tests.sh --repeat 3 --latency 100

# Run Post-Improvement tests
echo "Running Project B (Post-Improvement) tests..."
cd "$ROOT_DIR/Project_B_PostImprove_UI"
./run_tests.sh --repeat 3 --latency 100

# Aggregate results
cd "$ROOT_DIR"
python - <<'PY'
import json,os
root = os.getcwd()
pre = os.path.join(root,'Project_A_PreImprove_UI','results','results_pre.json')
post = os.path.join(root,'Project_B_PostImprove_UI','results','results_post.json')
out = os.path.join(root,'results','aggregated_metrics.json')
with open(pre) as f: rpre = json.load(f)
with open(post) as f: rpost = json.load(f)
# simple aggregation; add more metrics as needed
a = {'pre': rpre, 'post': rpost}
with open(out,'w') as f: json.dump(a,f, indent=2)
print('Aggregated metrics written to', out)
PY

# copy screenshots and logs into root results folder
mkdir -p "$ROOT_DIR/results/screenshots/pre" "$ROOT_DIR/results/screenshots/post"
cp Project_A_PreImprove_UI/screenshots/* "$ROOT_DIR/results/screenshots/pre/" || true
cp Project_B_PostImprove_UI/screenshots/* "$ROOT_DIR/results/screenshots/post/" || true

python "${ROOT_DIR}/scripts/generate_compare_report.py"

echo "All done. Artifacts in results/" 
