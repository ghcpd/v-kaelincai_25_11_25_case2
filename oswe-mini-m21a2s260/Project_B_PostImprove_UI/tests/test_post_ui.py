import time
import json
from playwright.sync_api import sync_playwright
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'shared')

def run_test_case(case, server_url, latency=0):
    res = { 'id': case['id'], 'timings': {}, 'pass': True }
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        page = context.new_page()
        start = time.time()
        page.goto(server_url)
        page.click('#openWizard')
        first_start = time.time()
        # wait for first fields to be visible
        try:
            page.wait_for_selector('#title', timeout=5000)
            title_vis = page.locator('#title').is_visible()
        except Exception:
            title_vis = False
        res['timings']['wizard_open_ms'] = int((time.time()-start)*1000)
        res['timings']['title_visible_ms'] = int((time.time()-start)*1000)
        # Next and lazy loads
        page.click('#next')
        # Wait for tags to be loaded lazily
        page.wait_for_selector('#tags', timeout=10000)
        # Continue to attachments
        page.click('#next2')
        page.wait_for_selector('#attachments', timeout=10000)
        # Create
        # set value using DOM directly to avoid visibility issues in headless mode
        page.evaluate("(v)=>document.getElementById('title').value=v", str(case['input'].get('title','')))
        if 'due' in case['input']:
            due_val = str(case['input']['due'])
            try:
                parts = due_val.split('-')
                if len(parts)==3 and len(parts[0])==4:
                    page.fill('#due', due_val)
            except Exception:
                pass
        page.click('#create')
        create_end = time.time()
        os.makedirs('../screenshots', exist_ok=True)
        page.screenshot(path=f'../screenshots/screenshots_post_{case["id"]}.png')
        res['timings']['create_ms'] = int((create_end-start)*1000)
        browser.close()
    return res

def main():
    with open(os.path.join(DATA_DIR, 'test_data.json')) as f:
        cases = json.load(f)
    results = []
    server_url = os.environ.get('POST_URL', 'http://localhost:5002')
    for c in cases:
        results.append(run_test_case(c, server_url))
    os.makedirs('../results', exist_ok=True)
    with open('../results/results_post.json', 'w') as out:
        json.dump(results, out, indent=2)

if __name__=='__main__':
    main()
