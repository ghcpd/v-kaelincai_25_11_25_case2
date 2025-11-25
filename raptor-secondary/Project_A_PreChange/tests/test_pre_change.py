import json
import os
import sys
import threading
import time
from statistics import median

import httpx
import uvicorn

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(ROOT, "src"))
sys.path.append(os.path.join(ROOT, "mocks"))

from cart_service_v1 import CartServiceV1
import mock_server_v1


DATA_PATH = os.path.join(ROOT, "data", "test_data.json")
RESULTS_DIR = os.path.join(ROOT, "results")
LOGS_DIR = os.path.join(ROOT, "logs")
RESULTS_PATH = os.path.join(RESULTS_DIR, "results_pre.json")
METRICS_PATH = os.path.join(RESULTS_DIR, "metrics_pre.json")
LOG_PATH = os.path.join(LOGS_DIR, "log_pre.txt")

V1_PORT = int(os.getenv("V1_PORT", "8001"))
V1_BASE_URL = os.getenv("V1_BASE_URL", f"http://localhost:{V1_PORT}")


def start_mock_server():
    config = uvicorn.Config(mock_server_v1.app, host="0.0.0.0", port=V1_PORT, log_level="warning")
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    # Wait for server to be up
    client = httpx.Client()
    for _ in range(30):
        try:
            resp = client.get(f"{V1_BASE_URL}/health", timeout=0.5)
            if resp.status_code == 200:
                break
        except Exception:
            pass
        time.sleep(0.1)
    else:
        raise RuntimeError("Mock server v1 failed to start")

    return server, thread


def run_tests():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    server, thread = start_mock_server()

    svc = CartServiceV1(base_url=V1_BASE_URL)

    results = []
    latencies = []
    passes = 0

    for case in test_cases:
        case_id = case["id"]
        expected = case.get("expected_pre", {})
        start = time.perf_counter()
        result = svc.check_stock(case["input"].get("sku"), case_id=case_id)
        total_latency_ms = (time.perf_counter() - start) * 1000
        latencies.append(total_latency_ms)

        # Evaluate
        ok = True
        if expected.get("available") is not None:
            ok = ok and (result.available == expected["available"])
        if expected.get("quantity") is not None:
            ok = ok and (result.quantity == expected["quantity"])
        if expected.get("note") is not None:
            ok = ok and (result.note == expected["note"])

        passes += 1 if ok else 0

        result_entry = {
            "case_id": case_id,
            "description": case.get("description"),
            "input": case.get("input"),
            "expected": expected,
            "actual": {
                "available": result.available,
                "quantity": result.quantity,
                "note": result.note,
                "http_status": result.http_status,
                "latency_ms": result.latency_ms,
            },
            "total_latency_ms": total_latency_ms,
            "pass": ok,
        }
        results.append(result_entry)

    svc.close()

    # Save results
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    metrics = {
        "cases": len(test_cases),
        "passes": passes,
        "failures": len(test_cases) - passes,
        "latency_ms": {
            "p50": percentile(latencies, 50),
            "p95": percentile(latencies, 95),
            "max": max(latencies) if latencies else None,
            "min": min(latencies) if latencies else None,
        },
    }
    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    # write log
    with open(LOG_PATH, "w", encoding="utf-8") as logf:
        for r in results:
            logf.write(json.dumps(r) + "\n")

    # Shutdown server
    server.should_exit = True
    thread.join(timeout=2)

    return metrics


def percentile(data, p):
    if not data:
        return None
    data_sorted = sorted(data)
    k = (len(data_sorted) - 1) * (p / 100)
    f = int(k)
    c = min(f + 1, len(data_sorted) - 1)
    if f == c:
        return data_sorted[int(k)]
    return data_sorted[f] * (c - k) + data_sorted[c] * (k - f)


if __name__ == "__main__":
    m = run_tests()
    print(json.dumps(m, indent=2))


# Pytest entrypoint
def test_pre_change_passes():
    metrics = run_tests()
    assert metrics["failures"] == 0, f"Pre-change failures: {metrics}"
