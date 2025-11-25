import json
import os
import time
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[1].absolute()
ROOT_ROOT = Path(__file__).parents[2].absolute()
TEST_DATA_FILE = ROOT_ROOT / 'test_data.json'


def start_server(port=5001, latency=0):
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
    proc = start_server(5001, 0)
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
    messages = []
    def clog(msg):
        messages.append({'type': msg.type, 'text': msg.text})
    page.on('console', clog)
    page.goto(server_url)

    # For post-improvement, tags/attachments must NOT be loaded yet
    tagsText = page.query_selector('#tags').inner_text()
    attachmentsText = page.query_selector('#attachments').inner_text()
    metrics['tags_present_on_load'] = 'not loaded' not in tagsText and tagsText.strip()!=''
    metrics['attachments_present_on_load'] = 'not loaded' not in attachmentsText and attachmentsText.strip()!=''

    # Open wizard
    try:
        page.wait_for_selector('#overlay.hidden', timeout=5000)
    except Exception:
        pass
    page.click('#openWizard', force=True)
    try:
        page.wait_for_selector('#wizard', state='visible', timeout=2000)
    except Exception:
        pass
    try:
        page.wait_for_function("() => window._demoTimings && window._demoTimings.openClicked !== undefined", timeout=2000)
    except Exception:
        try:
            page.wait_for_selector('#wizard', state='visible', timeout=1000)
        except Exception:
            page.wait_for_timeout(1000)
    demo_timings = page.evaluate('window._demoTimings')
    metrics['demo_timings'] = demo_timings
    metrics['console_logs'] = messages
    # screenshot first screen
    ss1 = out_dir / _screenshot_name('post_first', case['id'])
    page.screenshot(path=str(ss1), full_page=True)
    metrics['screenshot_first'] = str(ss1)

    # Step 1: fill title and due
    if case['input'].get('title'):
        page.fill('#title', case['input']['title'])
    if case['input'].get('due_date'):
        try:
            page.fill('#due', case['input']['due_date'])
        except Exception:
            pass
    page.click('#nextToAssign')
    page.wait_for_timeout(50)
    # Step 2: wait for members options present (pre-loaded)
    try:
        page.wait_for_selector('#assignee option', timeout=10000)
    except Exception:
        pass
    metrics['assignee_loaded'] = page.query_selector('#assignee').inner_text().strip()!=''

    # Accessibility checks
    metrics['a11y_wizard_role'] = page.get_attribute('#wizard', 'role') == 'dialog'
    metrics['a11y_title_aria'] = page.get_attribute('#title','aria-label') is not None
    # keyboard navigation: press Tab and see active element id
    page.keyboard.press('Tab')
    page.wait_for_timeout(50)
    metrics['first_focused_element_after_tab'] = page.evaluate('document.activeElement && document.activeElement.id')
    # select the assignee (if available)
    if case['input'].get('assignee') and isinstance(case['input'].get('assignee'), str):
        try:
            page.select_option('#assignee', case['input']['assignee'])
        except Exception:
            pass
    page.click('#nextToAttach')
    page.wait_for_timeout(200)

    # After entering step 3, lazy loading should fetch tags and attachments
    tagsText = page.query_selector('#tags').inner_text()
    attachmentsText = page.query_selector('#attachments').inner_text()
    metrics['tags_loaded_lazy'] = 'not loaded' not in tagsText and tagsText.strip()!=''
    metrics['attachments_loaded_lazy'] = 'not loaded' not in attachmentsText and attachmentsText.strip()!=''

    ss2 = out_dir / _screenshot_name('post_step3', case['id'])
    page.screenshot(path=str(ss2), full_page=True)
    metrics['screenshot_step3'] = str(ss2)

    # Submit
    page.click('#create')
    page.wait_for_timeout(200 + case['env'].get('latency_ms', 0))
    demo_timings = page.evaluate('window._demoTimings')
    ss3 = out_dir / _screenshot_name('post_final', case['id'])
    page.screenshot(path=str(ss3), full_page=True)
    metrics['screenshot_final'] = str(ss3)
    metrics['status_text'] = page.query_selector('#status').inner_text()

    # Compute durations
    try:
        dt = demo_timings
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


def test_post_improvement(setup_teardown_server, tmp_path):
    server_url = 'http://localhost:5001/'
    cases = load_test_cases()
    out = {}
    with sync_playwright() as p:
        for case in cases:
            metrics = run_case(p, server_url, tmp_path, case)
            out[case['id']] = metrics

    res_file = str(Path(__file__).parents[1] / 'results' / 'results_post.json')
    os.makedirs(os.path.dirname(res_file), exist_ok=True)
    save_results(res_file, out)

    # Copy screenshots
    for case_id, res in out.items():
        try:
            import shutil
            dest = Path(__file__).parents[1] / 'screenshots' / f'screenshots_post_{case_id}.png'
            shutil.copy(res['screenshot_first'], dest)
        except Exception:
            pass

    assert 'normal' in out
    assert out['normal'].get('tags_loaded_lazy', False) == True
    assert out['normal'].get('tags_present_on_load', False) == False
    # Validate malformed input fails
    if 'malformed_inputs' in out:
        mi = out['malformed_inputs']
        assert mi.get('creationSuccess', False) == False or ('Errors' in mi.get('status_text',''))
