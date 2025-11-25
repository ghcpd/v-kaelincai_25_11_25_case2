import os
import sys
import subprocess
import time
import json
import requests

ROOT = os.path.dirname(os.path.dirname(__file__))
# make sure src package is importable when pytest collects from tests dir
import sys
sys.path.insert(0, ROOT)
MOCK_V2_PORT = 6001
MOCK_V1_PORT = 5001

def start_mock(cmd_path, port):
    env = os.environ.copy()
    cmd = [sys.executable, cmd_path]
    p = subprocess.Popen(cmd, env=env)
    return p

from src.cart_service_v2 import CartServiceV2

def load_cases():
    with open(os.path.join(ROOT, 'data', 'test_data.json')) as f:
        return json.load(f)

def test_post_change_end_to_end(tmp_path):
    # start v1 for fallback
    v1_cmd = os.path.join(ROOT, '..', 'Project_A_PreChange', 'mocks', 'mock_v1.py')
    v1_proc = start_mock(v1_cmd, MOCK_V1_PORT)

    v2_cmd = os.path.join(ROOT, '..', 'Project_B_PostChange', 'mocks', 'mock_v2.py')
    v2_proc = start_mock(v2_cmd, MOCK_V2_PORT)

    time.sleep(0.6)
    try:
        svc = CartServiceV2(f'http://127.0.0.1:{MOCK_V2_PORT}', legacy_url=f'http://127.0.0.1:{MOCK_V1_PORT}')
        cases = load_cases()
        results = []
        for c in cases:
            inp = c['input']
            t0 = time.time()
            try:
                out = svc.check_stock(inp.get('sku'), region=inp.get('regionId'), warehouse=inp.get('warehouseGroup'), timeout=1.5)
            except Exception as e:
                out = {'error': str(e)}
            dur = time.time() - t0
            ok = False
            expected = c['expected']
            if out.get('http_status') == expected.get('http_status'):
                if expected.get('parsed') is None:
                    ok = out.get('parsed') is None
                else:
                    parsed = out.get('parsed', {})
                    ok = parsed.get('available') == expected['parsed'].get('available') and parsed.get('quantity') == expected['parsed'].get('quantity')

            results.append({'id': c['id'], 'duration': dur, 'ok': ok, 'out': out, 'expected': expected})

        # write results
        res_file = os.path.join(ROOT, 'results', 'results_post.json')
        os.makedirs(os.path.dirname(res_file), exist_ok=True)
        with open(res_file, 'w') as f:
            json.dump(results, f, indent=2)

        failed = [r for r in results if not r['ok']]
        # post-change should match expected behavior and handle async/pending and fallbacks
        assert len(failed) == 0

    finally:
        v2_proc.terminate()
        v1_proc.terminate()
        v2_proc.wait(timeout=3)
        v1_proc.wait(timeout=3)
