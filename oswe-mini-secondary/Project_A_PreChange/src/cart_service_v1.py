import requests
import time

class CartServiceV1:
    """Simple pre-change cart service that calls legacy /api/v1/checkStock.

    It ignores regionId and warehouseGroup.
    """
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')

    def check_stock(self, sku, timeout=5):
        payload = {"sku": sku}
        url = f"{self.base_url}/api/v1/checkStock"
        start = time.time()
        try:
            resp = requests.post(url, json=payload, timeout=timeout)
            latency = time.time() - start
            resp.raise_for_status()
            data = resp.json()
            # Expected v1 response: {sku, available, quantity}
            return {
                "http_status": resp.status_code,
                "parsed": {
                    "sku": data.get("sku"),
                    "available": bool(data.get("available")),
                    "quantity": int(data.get("quantity", 0)),
                    "note": "v1",
                },
                "latency": latency,
            }
        except Exception as e:
            # Determine HTTP status if available (requests HTTPError has .response)
            status = 503
            resp = getattr(e, 'response', None)
            try:
                if resp is not None and hasattr(resp, 'status_code'):
                    status = resp.status_code
            except Exception:
                status = 503
            return {"http_status": status,
                    "error": str(e), "latency": time.time() - start}


if __name__ == "__main__":
    # quick manual test
    import sys
    svc = CartServiceV1(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5001")
    print(svc.check_stock("ABC123"))
