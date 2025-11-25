import json
import os
import sys
import threading
import time
from statistics import mean

import httpx
import uvicorn

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(ROOT, "src"))
sys.path.append(os.path.join(ROOT, "mocks"))

from cart_service_v2 import CartServiceV2
import mock_server_v1  # reused for fallback
import mock_server_v2

DATA_PATH = os.path.join(ROOT, "data", "test_data.json")
RESULTS_DIR = os.path.join(ROOT, "results")
LOGS_DIR = os.path.join(ROOT, "logs")
RESULTS_PATH = os.path.join(RESULTS_DIR, "results_post.json")
METRICS_PATH = os.path.join(RESULTS_DIR, "metrics_post.json")
LOG_PATH = os.path.join(LOGS_DIR, "log_post.txt")

V1_PORT = int(os.getenv("V1_PORT", "8001"))
V2_PORT = int(os.getenv("V2_PORT", "8002"))
V1_BASE_URL = os.getenv("V1_BASE_URL", f"http://localhost:{V1_PORT}")
V2_BASE_URL = os.getenv("V2_BASE_URL", f"http://localhost:{V2_PORT}")


def start_mock_server(app, port):
    config = uvicorn.Config(app, host="0.0.0.0", port=port, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    client = httpx.Client()
    base_url = f"http://localhost:{port}"
    for _ in range(30):
        try:
            resp = client.get(f"{base_url}/health", timeout=0.5)
            if resp.status_code == 200:
                break
        except Exception:
            pass
        time.sleep(0.1)
    else:
        raise RuntimeError(f"Mock server on port {port} failed to start")

    return server, thread


def run_tests():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    server_v1, thread_v1 = start_mock_server(mock_server_v1.app, V1_PORT)
    server_v2, thread_v2 = start_mock_server(mock_server_v2.app, V2_PORT)

    svc = CartServiceV2(base_url=V2_BASE_URL, v1_base_url=V1_BASE_URL)

    results = []
    latencies = []
    retry_counts = []
    poll_counts = []
    fallbacks = 0
    passes = 0

    for case in test_cases:
        case_id = case["id"]
        expected = case.get("expected_post", {})
        retry_cfg = None
        if "mock_v2" in case and isinstance(case["mock_v2"], dict):
            retry_cfg = case["mock_v2"].get("retry")
        max_polls = None
        poll_interval = None
        if "mock_v2" in case and isinstance(case["mock_v2"], dict):
            max_polls = case["mock_v2"].get("max_polls")
            poll_interval = case["mock_v2"].get("poll_interval_ms")
        kwargs = {}
        if retry_cfg:
            kwargs["retry_config"] = retry_cfg
        if max_polls:
            kwargs["max_poll_attempts"] = max_polls
        if poll_interval:
            kwargs["poll_interval"] = poll_interval / 1000.0

        start = time.perf_counter()
        result = svc.check_stock(
            case["input"].get("sku"),
            case["input"].get("regionId"),
            case["input"].get("warehouseGroup"),
            case_id=case_id,
            **kwargs,
        )
        total_latency_ms = (time.perf_counter() - start) * 1000
        latencies.append(total_latency_ms)
        retry_counts.append(result.retries)
        poll_counts.append(result.polls)
        if result.fallback_used:
            fallbacks += 1

        ok = True
        if expected.get("available") is not None:
            ok = ok and (result.available == expected["available"])
        if expected.get("quantity") is not None:
            ok = ok and (result.quantity == expected["quantity"])
        if expected.get("status") is not None:
            ok = ok and (result.status == expected["status"])
        if expected.get("source") is not None:
            ok = ok and (result.source == expected["source"])

        passes += 1 if ok else 0

        result_entry = {
            "case_id": case_id,
            "description": case.get("description"),
            "input": case.get("input"),
            "expected": expected,
            "actual": {
                "available": result.available,
                "quantity": result.quantity,
                "status": result.status,
                "source": result.source,
                "note": result.note,
                "http_status": result.http_status,
                "latency_ms": result.latency_ms,
                "retries": result.retries,
                "polls": result.polls,
                "fallback_used": result.fallback_used,
            },
            "total_latency_ms": total_latency_ms,
            "pass": ok,
        }
        results.append(result_entry)

    svc.close()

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
        "retries": {
            "avg": mean(retry_counts) if retry_counts else 0,
            "max": max(retry_counts) if retry_counts else 0,
        },
        "polls": {
            "avg": mean(poll_counts) if poll_counts else 0,
            "max": max(poll_counts) if poll_counts else 0,
        },
        "fallbacks": fallbacks,
    }

    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    with open(LOG_PATH, "w", encoding="utf-8") as logf:
        for r in results:
            logf.write(json.dumps(r) + "\n")

    server_v1.should_exit = True
    server_v2.should_exit = True
    thread_v1.join(timeout=2)
    thread_v2.join(timeout=2)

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
def test_post_change_passes():
    metrics = run_tests()
    assert metrics["failures"] == 0, f"Post-change failures: {metrics}"
