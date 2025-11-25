import requests
import time
from datetime import datetime, timezone

class CartServiceV2:
    """Post-change cart service that calls /api/v2/stock/availability.

    Implements adapter / fallback to legacy v1 if needed.
    Handles async 'pending' responses by polling status endpoint using correlation_id.
    """
    def __init__(self, base_url, legacy_url=None, default_region='ap-sg-1', default_warehouse='WG-1'):
        self.base_url = base_url.rstrip('/')
        self.legacy = legacy_url.rstrip('/') if legacy_url else None
        self.default_region = default_region
        self.default_warehouse = default_warehouse

    def _call_v2(self, sku, region, warehouse, timeout=5):
        url = f"{self.base_url}/api/v2/stock/availability"
        payload = {"sku": sku, "regionId": region, "warehouseGroup": warehouse}
        resp = requests.post(url, json=payload, timeout=timeout)
        resp.raise_for_status()
        return resp.json(), resp.status_code

    def _poll_status(self, correlation_id, attempts=3, interval=1, timeout=3):
        url = f"{self.base_url}/api/v2/stock/availability/status/{correlation_id}"
        for i in range(attempts):
            try:
                resp = requests.get(url, timeout=timeout)
                if resp.status_code == 200:
                    j = resp.json()
                    # only return once status becomes confirmed
                    if j.get('availabilityStatus') == 'confirmed':
                        return j, resp.status_code
            except Exception:
                pass
            time.sleep(interval)
        return None, 504

    def _fallback_to_v1(self, sku, timeout=5):
        if not self.legacy:
            return None
        url = f"{self.legacy}/api/v1/checkStock"
        resp = requests.post(url, json={"sku": sku}, timeout=timeout)
        resp.raise_for_status()
        return resp.json()

    def check_stock(self, sku, region=None, warehouse=None, timeout=5):
        region = region or self.default_region
        warehouse = warehouse or self.default_warehouse
        t0 = time.time()
        try:
            data, status = self._call_v2(sku, region, warehouse, timeout=timeout)
        except Exception as e:
            # Only fallback to v1 for server errors (5xx) or network/timeouts
            resp = getattr(e, 'response', None)
            status_code = resp.status_code if resp is not None else None
            if status_code is None or (isinstance(status_code, int) and status_code >= 500):
                try:
                    v1 = self._fallback_to_v1(sku, timeout=timeout)
                    return {
                        'http_status': status_code or 502,
                        'parsed': {'sku': sku, 'available': bool(v1.get('available')), 'quantity': int(v1.get('quantity', 0)), 'note': 'fallback-v1'},
                        'latency': time.time()-t0,
                        'fallback': True
                    }
                except Exception as e2:
                    return {'http_status': 503, 'error': str(e2), 'latency': time.time()-t0}
            # for client errors (400..499) return the error without fallback
            return {'http_status': status_code or 400, 'parsed': None, 'latency': time.time()-t0, 'fallback': False}

        # v2 returns: sku, available, quantity, availabilityStatus (confirmed|pending), correlationId(optional), syncTimestamp
        if data.get('availabilityStatus') == 'confirmed':
            return {
                'http_status': status,
                'parsed': {'sku': data.get('sku'), 'available': bool(data.get('available')), 'quantity': int(data.get('quantity', 0)), 'note': 'v2-confirmed'},
                'latency': time.time()-t0,
                'fallback': False
            }

        if data.get('availabilityStatus') == 'pending':
            # try polling status endpoint if provided
            cid = data.get('correlationId')
            if cid:
                final, st = self._poll_status(cid, attempts=5, interval=0.5)
                if final and final.get('availabilityStatus') == 'confirmed':
                    return {'http_status': st, 'parsed': {'sku': final.get('sku'), 'available': bool(final.get('available')), 'quantity': int(final.get('quantity', 0)), 'note': 'v2-confirmed-after-poll'}, 'latency': time.time()-t0, 'fallback': False}
            # fallback to legacy heuristic when pending unresolved
            return {'http_status': status, 'parsed': {'sku': sku, 'available': False, 'quantity': 0, 'note':'v2-pending-fallback'}, 'latency': time.time()-t0, 'fallback': False}


if __name__ == '__main__':
    import sys
    svc = CartServiceV2(sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:6001', legacy_url=sys.argv[2] if len(sys.argv) > 2 else None)
    print(svc.check_stock('ABC123'))
