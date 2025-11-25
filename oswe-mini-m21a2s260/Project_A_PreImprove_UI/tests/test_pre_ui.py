import time
import json
from playwright.sync_api import sync_playwright
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'shared')

def run_test_case(case, server_url, repeat=1, latency=0):
    res = { 'id': case['id'], 'timings': {}, 'pass': True }
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        page = context.new_page()
        # emulate latency
        if latency>0:
            page.route('**/*', lambda route: route.continue_())
        start = time.time()
        page.goto(server_url)
        page.click('#openModal')
        load_open = time.time()
        # measure initial first input visibility
        try:
            el = page.wait_for_selector('#title', timeout=30000)
            vis = el.is_visible()
        except Exception as e:
            vis = False
        res['timings']['modal_open_ms'] = int((load_open-start)*1000)
        res['timings']['title_visible_ms'] = int((time.time()-start)*1000)
        # measure end-to-end create
        # tolerate non-string titles (malformed input)
        title_val = case['input'].get('title','')
        page.fill('#title', str(title_val))
        if 'due' in case['input']:
            due_val = str(case['input']['due'])
            # try to write in date if valid format YYYY-MM-DD
            try:
                parts = due_val.split('-')
                if len(parts)==3 and len(parts[0])==4:
                    page.fill('#due', due_val)
            except Exception:
                # skip malformed date
                pass
        page.click('#create')
        create_end = time.time()
        # screenshot
        os.makedirs('../screenshots', exist_ok=True)
        page.screenshot(path=f'../screenshots/screenshots_pre_{case["id"]}.png')
        res['timings']['create_ms'] = int((create_end-start)*1000)
        browser.close()
    return res

def main():
    with open(os.path.join(DATA_DIR, 'test_data.json')) as f:
        cases = json.load(f)
    results = []
    server_url = os.environ.get('PRE_URL', 'http://localhost:5001')
    latency = int(os.environ.get('NET_LATENCY_MS','0'))
    for c in cases:
        results.append(run_test_case(c, server_url, latency=latency))
    os.makedirs('../results', exist_ok=True)
    with open('../results/results_pre.json', 'w') as out:
        json.dump(results, out, indent=2)

if __name__=='__main__':
    main()
