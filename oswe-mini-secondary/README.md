# API Migration Experiment — Pre -> Post (v1 -> v2)

This workspace contains two self-contained Python projects demonstrating a migration from a legacy API /api/v1/checkStock to a new region-aware /api/v2/stock/availability.

Structure
- Project_A_PreChange — legacy integration (pre-change)
- Project_B_PostChange — new integration with adapter, async handling, fallback (post-change)
- scripts/generate_report.py — aggregates results and writes compare_report.md
- test_data.json — canonical shared test cases
- run_all.sh / run_all.ps1 — master script to run both projects and create comparison artifacts

How to run the full workflow (Linux/macOS)
```
./run_all.sh
```

On Windows (Powershell):
```
./run_all.ps1
```

Outputs
- results/results_pre.json — test outputs for pre-change
- results/results_post.json — test outputs for post-change
- results/aggregated_metrics.json — aggregated metrics
- results/compare_report.md — human readable comparison and recommendations

Notes
- Tests spin up mock HTTP servers locally to emulate both /api/v1 and /api/v2 behaviors; these are simple Flask applications.
- The project includes fallback/adaptor logic in Project_B_PostChange to maintain backward compatibility and handle async pending responses.
