import json
import time
import os
import sys
import subprocess
import socket
import pytest
sys.path.append(os.path.join(os.path.dirname(__file__)))
from test_post_ui import run_test_case


def wait_for_port(port, host='127.0.0.1', timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.connect((host, port))
                return True
            except Exception:
                time.sleep(0.2)
    return False


@pytest.fixture(scope='module', autouse=True)
def start_server():
    p = subprocess.Popen([sys.executable, os.path.join(os.path.dirname(__file__), '..', 'server', 'server.py')], cwd=os.path.join(os.path.dirname(__file__), '..'))
    assert wait_for_port(5002, timeout=5), 'server start failed'
    yield
    p.terminate()

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'shared')

@pytest.mark.parametrize('case', json.load(open(os.path.join(DATA_DIR, 'test_data.json'))))
def test_post_case(case):
    server_url = os.environ.get('POST_URL', 'http://localhost:5002')
    res = run_test_case(case, server_url)
    assert 'timings' in res
    assert res['timings']['wizard_open_ms'] >= 0
    outdir = os.path.join(os.path.dirname(__file__), '..', 'results')
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'results_post.json'), 'w') as f:
        json.dump([res], f, indent=2)
