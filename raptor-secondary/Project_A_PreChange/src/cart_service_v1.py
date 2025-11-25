import os
import time
from dataclasses import dataclass
from typing import Optional, Dict, Any

import httpx


@dataclass
class AvailabilityResult:
    available: bool
    quantity: Optional[int]
    note: str
    http_status: int
    raw: Dict[str, Any]
    latency_ms: float


class CartServiceV1:
    def __init__(self, base_url: Optional[str] = None, timeout: float = None):
        self.base_url = base_url or os.getenv("V1_BASE_URL", "http://localhost:8001")
        self.timeout = timeout or float(os.getenv("V1_TIMEOUT", "2.0"))
        self.client = httpx.Client(timeout=self.timeout)

    def check_stock(self, sku: Any, case_id: Optional[str] = None) -> AvailabilityResult:
        """
        Call legacy /api/v1/checkStock endpoint.
        Sends JSON: {"sku": <string>}. Returns JSON: {"sku": "ABC", "available": true, "quantity": 12}.
        """
        url = f"{self.base_url}/api/v1/checkStock"
        headers = {}
        if case_id:
            headers["X-Test-Case"] = case_id

        payload = {"sku": sku}
        start = time.perf_counter()
        try:
            resp = self.client.post(url, json=payload, headers=headers)
            latency_ms = (time.perf_counter() - start) * 1000
        except Exception as e:
            latency_ms = (time.perf_counter() - start) * 1000
            return AvailabilityResult(
                available=False,
                quantity=None,
                note=f"exception:{e}",
                http_status=0,
                raw={"error": str(e)},
                latency_ms=latency_ms,
            )

        data = None
        try:
            data = resp.json()
        except Exception:
            data = {"error": "invalid_json", "body": resp.text}

        available = bool(data.get("available")) if isinstance(data, dict) else False
        quantity = data.get("quantity") if isinstance(data, dict) else None

        note = "confirmed" if resp.is_success and available else "out_of_stock" if resp.is_success else "error"

        return AvailabilityResult(
            available=available,
            quantity=quantity,
            note=note,
            http_status=resp.status_code,
            raw=data if isinstance(data, dict) else {"raw": data},
            latency_ms=latency_ms,
        )

    def close(self):
        self.client.close()
