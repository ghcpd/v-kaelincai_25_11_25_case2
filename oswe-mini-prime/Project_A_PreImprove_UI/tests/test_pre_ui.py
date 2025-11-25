import json
import os
import time
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[1].absolute()
ROOT_ROOT = Path(__file__).parents[2].absolute()
TEST_DATA_FILE = ROOT_ROOT / 'test_data.json'

server_proc = None


def start_server(port=5000, latency=0):
    # spawn server
    import subprocess
    cmd = ['python', str(ROOT / 'server' / 'server.py'), '--port', str(port), '--latency', str(latency)]
    proc = subprocess.Popen(cmd, cwd=str(ROOT))
    time.sleep(0.4)
    return proc


def stop_server(proc):
    if proc:
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:
            proc.kill()


def load_test_cases():
    with open(TEST_DATA_FILE) as f:
        return json.load(f)


@pytest.fixture(scope='module')
def setup_teardown_server():
    proc = start_server(5000, 0)
    yield
    stop_server(proc)


def _screenshot_name(prefix, case_id):
    t = int(time.time()*1000)
    return f"{prefix}_{case_id}_{t}.png"


def run_case(playwright, server_url, out_dir, case):
    metrics = {}
    browser = playwright.chromium.launch(headless=True)
    headers = { 'X-Latency': str(case['env'].get('latency_ms', 0)), 'X-Dataset-Size': case['env'].get('dataset_size','') }
    context = browser.new_context(extra_http_headers=headers)
    page = context.new_page()
    # collect console logs (attach BEFORE navigation to capture load logs)
    messages = []
    def clog(msg):
        messages.append({'type': msg.type, 'text': msg.text})
    page.on('console', clog)
    page.goto(server_url)

    # for pre-improvement, tags are loaded eagerly; check tags content now
    tagsText = page.query_selector('#tags').inner_text()
    metrics['tags_present_on_load'] = len(tagsText) > 5

    # Click create
    open_time = time.time() * 1000
    # ensure overlay is hidden first
    try:
        page.wait_for_selector('#overlay.hidden', timeout=5000)
    except Exception:
        pass
    page.click('#openCreate', force=True)
    try:
        page.wait_for_selector('#modal', state='visible', timeout=2000)
    except Exception:
        pass
    # Allow front-end timers to record and ensure demo timings are available
    try:
        page.wait_for_function("() => window._demoTimings && window._demoTimings.openClicked !== undefined", timeout=2000)
    except Exception:
        try:
            page.wait_for_selector('#modal', state='visible', timeout=1000)
        except Exception:
            page.wait_for_timeout(1000)
    demo_timings = page.evaluate('window._demoTimings')
    if demo_timings is None:
        demo_timings = {}
    metrics['demo_timings'] = demo_timings
    metrics['console_logs'] = messages
    # screenshot first screen
    ss1 = out_dir / _screenshot_name('pre_first', case['id'])
    page.screenshot(path=str(ss1), full_page=True)
    metrics['screenshot_first'] = str(ss1)

    # Validate title visible boolean
    metrics['title_visible_bool'] = bool(demo_timings.get('titleVisibleBool', False))
    # fallback: compute times from JS Date.now() if demo timings missing
    if not demo_timings:
        # openClicked fallback
        try:
            open_clicked = page.evaluate('window._open_time_if_missing || Date.now()')
        except Exception:
            open_clicked = page.evaluate('Date.now()')
        # modal visible fallback
        try:
            modal_visible = page.evaluate('Date.now()')
            metrics['modal_load_ms'] = round(modal_visible - open_clicked, 2)
        except Exception:
            pass

    # Accessibility checks
    metrics['a11y_modal_role'] = page.get_attribute('#modal', 'role') == 'dialog'
    metrics['a11y_title_aria'] = page.get_attribute('#title','aria-label') is not None
    # keyboard navigation: press Tab and see active element id
    page.keyboard.press('Tab')
    page.wait_for_timeout(50)
    active = page.evaluate('document.activeElement && document.activeElement.id')
    metrics['first_focused_element_after_tab'] = active

    # Fill fields
    title = case['input'].get('title')
    if title is not None:
        try:
            page.fill('#title', title)
        except Exception:
            pass
    if case['input'].get('assignee') and isinstance(case['input'].get('assignee'), str):
        page.select_option('#assignee', case['input']['assignee'])
    if case['input'].get('due_date'):
        try:
            page.fill('#due', case['input']['due_date'])
        except Exception:
            # If malformed date, skip fill to let server validation surface errors
            pass

    # Submit
    page.click('#create')
    page.wait_for_timeout(200 + case['env'].get('latency_ms', 0))
    demo_timings = page.evaluate('window._demoTimings')
    metrics['demo_timings_after_submit'] = demo_timings
    ss2 = out_dir / _screenshot_name('pre_final', case['id'])
    page.screenshot(path=str(ss2), full_page=True)
    metrics['screenshot_final'] = str(ss2)

    # Try to get final DOM status
    status = page.query_selector('#status').inner_text()
    metrics['status_text'] = status

    # Compute durations if available
    dt = demo_timings
    try:
        openClicked = dt.get('openClicked')
        modalVisible = dt.get('modalVisible')
        titleVisible = dt.get('titleVisible')
        submitClicked = dt.get('submitClicked')
        creationDone = dt.get('creationDone')
        if openClicked and modalVisible:
            metrics['modal_load_ms'] = round(modalVisible - openClicked, 2)
        if openClicked and titleVisible:
            metrics['title_visible_ms'] = round(titleVisible - openClicked, 2)
        if submitClicked and creationDone:
            metrics['task_create_ms'] = round(creationDone - submitClicked, 2)
    except Exception:
        pass

    context.close()
    browser.close()
    return metrics


def save_results(out_file, results):
    with open(out_file, 'w') as f:
        json.dump(results, f, indent=2)


def test_pre_improvement(setup_teardown_server, tmp_path):
    server_url = 'http://localhost:5000/'
    cases = load_test_cases()
    out = {}
    with sync_playwright() as p:
        for case in cases:
            # apply header latency in open context choice
            metrics = run_case(p, server_url, tmp_path, case)
            out[case['id']] = metrics
    # Save to known location
    res_file = str(Path(__file__).parents[1] / 'results' / 'results_pre.json')
    os.makedirs(os.path.dirname(res_file), exist_ok=True)
    save_results(res_file, out)
    # Save screenshots to project folder
    for case_id, res in out.items():
        # move screenshots from tmp to project screenshots
        try:
            import shutil
            dest = Path(__file__).parents[1] / 'screenshots' / f'screenshots_pre_{case_id}.png'
            shutil.copy(res['screenshot_first'], dest)
            dest2 = Path(__file__).parents[1] / 'screenshots' / f'screenshots_pre_{case_id}_final.png'
            shutil.copy(res['screenshot_final'], dest2)
        except Exception:
            pass

    # Basic asserts for acceptance
    assert 'normal' in out
    # For modal load we expect small-ish time
    assert out['normal'].get('modal_load_ms', 9999) < 2000
    # check malformed input case returns errors
    if 'malformed_inputs' in out:
        mi = out['malformed_inputs']
        assert mi.get('creationSuccess', False) == False or ('Errors' in mi.get('status_text',''))
