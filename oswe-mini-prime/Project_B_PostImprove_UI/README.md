# Project B - Post-Improvement (Wizard + Lazy Loading)

This project demonstrates the improved Create Task flow using a step-by-step wizard, lazy loading heavy modules (tags & attachments), and prioritizing important fields (title and due date) on the first screen.

How to run locally:

```bash
cd Project_B_PostImprove_UI
./setup.sh
```

Run tests:

```bash
./run_tests.sh --repeat 2 --latency 100
```
On Windows PowerShell:
```powershell
cd Project_B_PostImprove_UI
.\run_tests.ps1 -latency 100 -repeat 2
```

Results, logs and screenshots will be saved into the `results/`, `logs/`, and `screenshots/` folders.
