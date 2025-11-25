# Feature & Improvement – API Change (Legacy v1 ➜ v2 Migration)

## Scenario
- **Old API**: `POST /api/v1/checkStock` — payload `{ sku }`, returns `{ sku, available, quantity }`.
- **New API**: `POST /api/v2/stock/availability` — payload `{ sku, regionId, warehouseGroup }`, returns `{ sku, available, quantity, availabilityStatus, syncTimestamp }` with possible **`pending`** async status.
- **Goal**: Demonstrate before/after migration, handle async fields via polling, add fallback to v1, and validate with automated tests & metrics.

## Projects
- `Project_A_PreChange/` — legacy service calling **v1** only.
- `Project_B_PostChange/` — updated service calling **v2**, polling on `pending`, with **v1 fallback**.

Shared canonical test cases live at root `test_data.json` (copied into each project `data/`).

## Test Cases (≥5)
1. **normal_confirmed** — v2 immediate confirmed availability.
2. **boundary_zero** — quantity == 0 (out of stock logic).
3. **async_pending** — v2 returns `pending`, confirmed on subsequent poll.
4. **invalid_input** — missing `regionId`, non-string SKU ➜ validation error.
5. **high_latency_error** — v2 500/latency ➜ retry + v1 fallback.

## How to Run (one-click)
**Windows/PowerShell** (no bash needed):
```powershell
python -m venv venv; .\venv\Scripts\activate; pip install -r requirements.txt; python run_all.py
```

**bash**:
```bash
bash run_all.sh
```

Outputs (pytest-based):
- `results/results_pre.json` & `results/results_post.json`
- `results/aggregated_metrics.json`
- `compare_report.md`
- Project logs in `Project_A_PreChange/logs/` and `Project_B_PostChange/logs/`

## Mock Servers
- **Ports**: v1 at `8001`, v2 at `8002` (configurable via env `V1_PORT`, `V2_PORT`).
- **Behavior** driven by `test_data.json` per `X-Test-Case` header.

## Feature Flags & Fallback
- `CartServiceV2` supports env `ENABLE_V1_FALLBACK=1` (default) to retry v1 on v2 errors/timeouts.
- Polling: default `max_poll_attempts=3`, `poll_interval=0.1s`; overridden per test case when specified.

## Acceptance Criteria
- Post-change service calls **v2** with `{ sku, regionId, warehouseGroup }`.
- Correctly interprets `availabilityStatus` (including `pending` via polling).
- Graceful fallback to v1 on v2 failure.
- Tests validate normal, boundary, async, invalid, and error scenarios.

## Limitations
- Mocks emulate latency/errors but do not simulate full network variability or webhooks.
- No auth/TLS; suited for functional benchmarking.

## Rollout Recommendations
- Use feature flags; canary by region/warehouse group.
- Monitor p95 latency, fallback rate, error rate; add circuit breaker thresholds.
- Increase observability: log `availabilityStatus`, poll counts, fallback triggers.
