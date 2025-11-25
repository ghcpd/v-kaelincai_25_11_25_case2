Evaluation experiment comparing pre/post UI improvements. See the following:

- test_data.json — test cases
- run_all.sh — run both projects and gather results
- compare_report.md — post-run comparison summary

Success thresholds:
- modal_load_ms reduced >= 30%
- task_create_ms reduced >= 20%
- first-field visibility >= 95%

Limitations: Local browser, variability across machines, simplified network emulation.
