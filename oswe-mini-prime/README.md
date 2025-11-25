# UI/UX Improvement Experiment: Modal -> Wizard + Lazy Loading

This repository demonstrates a pre- and post-improvement demo and an automated test harness to evaluate UI/UX improvements for a "Create Task" modal.

Structure:
- Project_A_PreImprove_UI: Original modal that eagerly loads tags and attachments.
- Project_B_PostImprove_UI: Improved wizard with lazy loading and prioritized fields.
- test_data.json: Contains ≥5 test cases used by both projects.
- run_all.sh: Master script that runs both projects, executes tests, and produces a compare_report.md.
- results/: Aggregated results and artifacts.
- Acceptance criteria: modal_load_ms reduced by >=30%, task_create_ms reduced by >=20%, first-field visibility >=95%.

Run the complete experiment (POSIX shell):

```bash
./run_all.sh
```

On Windows, use PowerShell:

```powershell
.
\run_all.sh
```

Note: Each project includes a `run_tests.sh` script that sets up a virtual environment, runs the server, executes Playwright tests, and captures logs, screenshots, and results. See each project's README for usage details.

Limitations & Caveats:
- Browsers require Playwright's driver; the scripts include install steps.
- Network throttling is emulated at the server endpoints by adding configurable latency.
- In a production/CI environment use Docker for stronger reproducibility.

Acceptance criteria:
* modal_load_ms reduced by >=30% (pre->post)
* task_create_ms reduced by >=20% (pre->post)
* first-field (title/due) visible in first screen >=95%

The `compare_report.md` contains per-case comparisons and PASS/FAIL values based on these thresholds.

Recommendations:
- Run A/B tests and progressive rollout in real traffic.
- Collect telemetry on modal open success/failure and completion times.
- Monitor accessibility with automated tooling such as axe-core and real user sessions.
