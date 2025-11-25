import os
import time
from dataclasses import dataclass
from typing import Optional, Dict, Any

import httpx
from pathlib import Path
import importlib.util
from importlib.machinery import SourceFileLoader

# Optional fallback to v1
try:
    from Project_A_PreChange.src.cart_service_v1 import CartServiceV1
except Exception:
    CartServiceV1 = None  # type: ignore


@dataclass
class AvailabilityResultV2:
    available: bool
    quantity: Optional[int]
    status: str
    source: str
    note: str
    http_status: int
    raw: Dict[str, Any]
    latency_ms: float
    retries: int
    polls: int
    fallback_used: bool


class CartServiceV2:
    def __init__(self, base_url: Optional[str] = None, timeout: Optional[float] = None, enable_fallback: Optional[bool] = None, v1_base_url: Optional[str] = None):
        self.base_url = base_url or os.getenv("V2_BASE_URL", "http://localhost:8002")
        self.timeout = timeout or float(os.getenv("V2_TIMEOUT", "2.5"))
        self.enable_fallback = bool(int(os.getenv("ENABLE_V1_FALLBACK", "1"))) if enable_fallback is None else enable_fallback
        self.v1_base_url = v1_base_url or os.getenv("V1_BASE_URL", "http://localhost:8001")
        self.client = httpx.Client(timeout=self.timeout)
        v1_cls = CartServiceV1 or _try_load_v1_cls()
        self.v1_client = v1_cls(base_url=self.v1_base_url) if (self.enable_fallback and v1_cls) else None

    def check_stock(self, sku: Any, region_id: str, warehouse_group: str, case_id: Optional[str] = None,
                    max_poll_attempts: int = 3, poll_interval: float = 0.1,
                    retry_config: Optional[Dict[str, Any]] = None) -> AvailabilityResultV2:
        url = f"{self.base_url}/api/v2/stock/availability"
        headers = {}
        if case_id:
            headers["X-Test-Case"] = case_id
        payload = {
            "sku": sku,
            "regionId": region_id,
            "warehouseGroup": warehouse_group,
        }
        retries = 0
        polls = 0
        fallback_used = False
        start_total = time.perf_counter()

        # Basic input validation
        if not isinstance(sku, str) or not region_id or not warehouse_group:
            return AvailabilityResultV2(
                available=False,
                quantity=None,
                status="error",
                source="validation",
                note="invalid_input",
                http_status=400,
                raw={"error": "invalid_input"},
                latency_ms=(time.perf_counter() - start_total) * 1000,
                retries=retries,
                polls=polls,
                fallback_used=fallback_used,
            )

        retry_cfg = retry_config or {}
        max_retries = int(retry_cfg.get("max_retries", 0))
        retry_delay = float(retry_cfg.get("retry_delay_ms", 0)) / 1000.0

        resp_data = None
        http_status = 0
        latency_ms = 0.0
        raw_data = {}
        note = ""
        available = False
        quantity = None
        status = "error"

        while True:
            try:
                start = time.perf_counter()
                resp = self.client.post(url, json=payload, headers=headers)
                latency_ms = (time.perf_counter() - start) * 1000
                http_status = resp.status_code
                resp_data = resp.json()
            except Exception as e:
                resp_data = {"error": str(e)}
                http_status = 0
            if http_status >= 500 and retries < max_retries:
                retries += 1
                time.sleep(retry_delay)
                continue
            break

        if http_status == 200 and isinstance(resp_data, dict):
            status = resp_data.get("availabilityStatus") or resp_data.get("status") or "unknown"
            available = bool(resp_data.get("available")) if resp_data.get("available") is not None else False
            quantity = _safe_int(resp_data.get("quantity"))
            raw_data = resp_data
            note = "confirmed" if status == "confirmed" else "pending" if status == "pending" else status

            # handle pending via polling
            while status == "pending" and polls < max_poll_attempts:
                polls += 1
                time.sleep(poll_interval)
                try:
                    start_p = time.perf_counter()
                    poll_resp = self.client.post(url, json=payload, headers=headers)
                    latency_ms = (time.perf_counter() - start_p) * 1000  # overwrite with last call latency
                    http_status = poll_resp.status_code
                    resp_data = poll_resp.json()
                except Exception as e:
                    resp_data = {"error": str(e)}
                    http_status = 0
                if http_status == 200 and isinstance(resp_data, dict):
                    status = resp_data.get("availabilityStatus") or resp_data.get("status") or status
                    if resp_data.get("available") is not None:
                        available = bool(resp_data.get("available"))
                    if resp_data.get("quantity") is not None:
                        quantity = _safe_int(resp_data.get("quantity"))
                    raw_data = resp_data
                    if status == "confirmed":
                        note = "confirmed_after_poll"
                        break
                else:
                    break
        else:
            raw_data = resp_data if isinstance(resp_data, dict) else {"raw": resp_data}

        # fallback logic
        if self.enable_fallback and (http_status >= 500 or http_status == 0):
            if self.v1_client:
                fallback_used = True
                fallback_result = self.v1_client.check_stock(sku, case_id=case_id)
                return AvailabilityResultV2(
                    available=fallback_result.available,
                    quantity=fallback_result.quantity,
                    status="fallback_to_v1",
                    source="v1_fallback",
                    note="v2_failed_fallback_used",
                    http_status=fallback_result.http_status,
                    raw={"v2": raw_data, "v1": fallback_result.raw},
                    latency_ms=(time.perf_counter() - start_total) * 1000,
                    retries=retries,
                    polls=polls,
                    fallback_used=fallback_used,
                )

        return AvailabilityResultV2(
            available=available,
            quantity=_safe_int(quantity),
            status=status,
            source="v2",
            note=note,
            http_status=http_status,
            raw=raw_data,
            latency_ms=(time.perf_counter() - start_total) * 1000,
            retries=retries,
            polls=polls,
            fallback_used=fallback_used,
        )

    def close(self):
        self.client.close()
        if self.v1_client:
            self.v1_client.close()


def _safe_int(val):
    try:
        if val is None:
            return None
        return int(val)
    except Exception:
        return None


def _try_load_v1_cls():
    """Dynamically load CartServiceV1 from Project_A_PreChange if import failed."""
    try:
        root = Path(__file__).resolve().parents[2]
        v1_path = root / "Project_A_PreChange" / "src" / "cart_service_v1.py"
        if not v1_path.exists():
            return None
        spec = importlib.util.spec_from_loader(
            "pre_cart_service_v1", SourceFileLoader("pre_cart_service_v1", str(v1_path))
        )
        if not spec or not spec.loader:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return getattr(module, "CartServiceV1", None)
    except Exception:
        return None
