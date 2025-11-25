import os
import subprocess
import time
import json
import requests
import threading
import signal
import sys

ROOT = os.path.dirname(os.path.dirname(__file__))
# make imports work regardless of pytest working directory
import sys
sys.path.insert(0, ROOT)
MOCK_PORT = 5001

def start_mock():
    env = os.environ.copy()
    cmd = [sys.executable, os.path.join(ROOT, 'mocks', 'mock_v1.py')]
    p = subprocess.Popen(cmd, env=env)
    return p

from src.cart_service_v1 import CartServiceV1

def load_cases():
    with open(os.path.join(ROOT, 'data', 'test_data.json')) as f:
        return json.load(f)

def run_case(service, case):
    sku = case['input']['sku']
    res = service.check_stock(sku, timeout=2)
    return res

def test_pre_change_end_to_end(tmp_path):
    mock_proc = start_mock()
    time.sleep(0.5)
    try:
        svc = CartServiceV1(f'http://127.0.0.1:{MOCK_PORT}')
        cases = load_cases()
        results = []
        for c in cases:
            t0 = time.time()
            out = run_case(svc, c)
            t = time.time() - t0
            ok = False
            expected = c['expected']
            parsed_expected = expected.get('parsed')
            if 'http_status' in out and out['http_status'] == expected['http_status']:
                if parsed_expected is None:
                    ok = ('parsed' not in out) or out.get('parsed') is None
                else:
                    parsed = out.get('parsed', {})
                    ok = parsed.get('available') == parsed_expected.get('available') and parsed.get('quantity') == parsed_expected.get('quantity')

            results.append({
                'id': c['id'], 'duration': t, 'ok': ok, 'out': out, 'expected': expected
            })

        # write results
        res_file = os.path.join(ROOT, 'results', 'results_pre.json')
        os.makedirs(os.path.dirname(res_file), exist_ok=True)
        with open(res_file, 'w') as f:
            json.dump(results, f, indent=2)

        # assert all expected - we don't fail the whole suite, but check
        failed = [r for r in results if not r['ok']]
        # all cases should match expected behavior for v1
        assert len(failed) == 0

    finally:
        mock_proc.terminate()
        mock_proc.wait(timeout=3)
