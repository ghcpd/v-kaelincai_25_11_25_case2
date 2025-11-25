# Project A - Pre-Improvement (Broken Modal)

This project demonstrates the original Create Task modal with eager loading and suboptimal field order (important fields lower in form).

How to run locally:

1. Setup environment:

```bash
cd Project_A_PreImprove_UI
./setup.sh
```

2. Run tests:

```bash
./run_tests.sh --repeat 2 --latency 100
```
On Windows PowerShell:
```powershell
cd Project_A_PreImprove_UI
.\run_tests.ps1 -latency 100 -repeat 2
```

What the project includes:
- `src/`: static frontend reproducing the original modal.
- `server/`: Flask-based server serving static files and API endpoints.
- `tests/`: Playwright-based tests measuring performance and UX metrics.

Results, logs and screenshots will be saved into the `results/`, `logs/`, and `screenshots/` folders.
