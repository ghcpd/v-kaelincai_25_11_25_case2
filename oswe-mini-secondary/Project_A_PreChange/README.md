# Project_A_PreChange — Pre-change (legacy) implementation

This project simulates the legacy cart service which calls /api/v1/checkStock (no region awareness).

Contents
- src/cart_service_v1.py — client used by tests
- mocks/mock_v1.py — Flask app that emulates /api/v1/checkStock
- data/test_data.json — canonical test cases used by the harness
- tests/test_pre_change.py — end-to-end test harness that starts mocks, runs checks, and writes results
- results/results_pre.json — output produced by tests

Run locally (Linux/Mac):
```
./setup.sh
./run_tests.sh
```

Run on Windows Powershell:
```
./setup.ps1
./run_tests.ps1
```
