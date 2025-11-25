# Project_B_PostChange — Post-change (v2) implementation

This project implements the new /api/v2/stock/availability integration with regionId and warehouseGroup support.
It demonstrates an adapter strategy and asynchronous handling for 'pending' availability states, plus fallback to legacy v1 when v2 fails.

Contents
- src/cart_service_v2.py — client implementing v2 integration + polling + fallback
- mocks/mock_v2.py — Flask app that emulates /api/v2/stock/availability and status endpoints
- data/test_data.json — canonical test cases used by the harness
- tests/test_post_change.py — end-to-end test harness that starts mocks and v1 fallback mock and writes results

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
