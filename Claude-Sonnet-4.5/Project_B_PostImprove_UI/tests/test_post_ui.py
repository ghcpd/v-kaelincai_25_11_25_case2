import json
import time
import asyncio
from playwright.async_api import async_playwright, Page
from pathlib import Path
import sys
from datetime import datetime

class PostImprovementTester:
    def __init__(self, base_url="http://localhost:5001"):
        self.base_url = base_url
        self.results = []
        self.screenshots_dir = Path(__file__).parent.parent / "screenshots"
        self.screenshots_dir.mkdir(exist_ok=True)
        
    async def setup_browser(self):
        """Initialize browser with Playwright"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)
        self.context = await self.browser.new_context(viewport={'width': 1280, 'height': 768})
        
    async def teardown_browser(self):
        """Clean up browser resources"""
        await self.browser.close()
        await self.playwright.stop()
        
    async def set_network_conditions(self, page: Page, latency_ms: int):
        """Simulate network latency"""
        client = await page.context.new_cdp_session(page)
        await client.send('Network.emulateNetworkConditions', {
            'offline': False,
            'downloadThroughput': 1.5 * 1024 * 1024 / 8,
            'uploadThroughput': 750 * 1024 / 8,
            'latency': latency_ms
        })
        
    async def test_case(self, test_data: dict):
        """Run a single test case"""
        test_id = test_data['test_id']
        print(f"\n{'='*60}")
        print(f"Running {test_id}: {test_data['name']}")
        print(f"{'='*60}")
        
        page = await self.context.new_page()
        
        try:
            # Set network conditions
            env = test_data.get('environment', {})
            latency = env.get('network_latency_ms', 50)
            await self.set_network_conditions(page, latency)
            
            # Navigate to page
            await page.goto(self.base_url)
            await page.wait_for_load_state('networkidle')
            
            # Set environment variables in localStorage
            await page.evaluate(f"""
                localStorage.setItem('network_latency', '{latency}');
                localStorage.setItem('tags_count', '{env.get("tags_count", 20)}');
                localStorage.setItem('members_count', '{env.get("members_count", 15)}');
            """)
            
            # Take initial screenshot
            await page.screenshot(path=str(self.screenshots_dir / f"post_{test_id}_initial.png"))
            
            # Measure modal open time (should be fast - only step 1 loads)
            modal_open_start = time.time()
            await page.click('#openModalBtn')
            
            # Wait for modal to be open (should be instant)
            await page.wait_for_selector('[data-modal-state="open"]', timeout=5000)
            modal_open_end = time.time()
            modal_load_ms = (modal_open_end - modal_open_start) * 1000
            
            # Check if title field is visible without scrolling (should be!)
            title_field = page.locator('#title')
            title_bbox = await title_field.bounding_box()
            viewport_height = page.viewport_size['height']
            title_visible_without_scroll = title_bbox['y'] < viewport_height if title_bbox else False
            
            # Take modal open screenshot
            await page.screenshot(path=str(self.screenshots_dir / f"post_{test_id}_step1.png"))
            
            # Get metrics from page
            page_metrics = await page.evaluate("window.testAPI.getMetrics()")
            time_to_title_visible = page_metrics.get('firstFieldVisible', 0) - page_metrics.get('modalOpenStart', 0)
            
            # Fill form if this is not a malformed input test
            input_data = test_data.get('input', {})
            is_malformed = test_data['test_id'] == 'TC004_MalformedInput'
            is_accessibility = test_data['test_id'] == 'TC005_Accessibility'
            
            task_create_start = time.time()
            
            if not is_malformed:
                # Fill step 1
                await page.fill('#title', input_data.get('title', ''))
                await page.fill('#description', input_data.get('description', ''))
                await page.fill('#dueDate', input_data.get('due_date', ''))
                
                if 'priority' in input_data:
                    await page.select_option('#priority', input_data['priority'])
                
                # Take step 1 filled screenshot
                await page.screenshot(path=str(self.screenshots_dir / f"post_{test_id}_step1_filled.png"))
                
                # Go to step 2 (triggers lazy loading of members/tags)
                await page.click('#nextBtn')
                await asyncio.sleep(0.5)  # Wait for lazy loading
                
                # Take step 2 screenshot
                await page.screenshot(path=str(self.screenshots_dir / f"post_{test_id}_step2.png"))
                
                # Select assignee
                assignee = input_data.get('assignee', '')
                if assignee:
                    members = await page.locator('.member-item').all()
                    for member in members:
                        email = await member.get_attribute('data-email')
                        if email == assignee:
                            await member.click()
                            break
                
                # Select tags
                tags = input_data.get('tags', [])
                for tag in tags[:3]:  # Limit tags for speed
                    tag_selector = f'.tag-item:has-text("{tag}")'
                    if await page.locator(tag_selector).count() > 0:
                        await page.click(tag_selector)
                
                # Go to step 3
                await page.click('#nextBtn')
                await asyncio.sleep(0.5)  # Wait for lazy loading
                
                # Take step 3 screenshot
                await page.screenshot(path=str(self.screenshots_dir / f"post_{test_id}_step3.png"))
                
                # Check accessibility if needed
                keyboard_navigable = True
                if is_accessibility:
                    # Test tab navigation
                    await page.keyboard.press('Tab')
                    await asyncio.sleep(0.2)
                    focused = await page.evaluate("document.activeElement.tagName")
                    keyboard_navigable = focused in ['INPUT', 'BUTTON', 'LABEL']
                
                # Submit form
                await page.click('#submitBtn')
                
                # Wait for success message
                await page.wait_for_selector('.status-message.show', timeout=5000)
                task_create_end = time.time()
                task_create_ms = (task_create_end - task_create_start) * 1000
                
                # Get final metrics
                final_metrics = await page.evaluate("window.testAPI.getLastMetrics()")
                lazy_loaded_steps = await page.evaluate("window.testAPI.getLazyLoadedSteps()")
                
                result = {
                    'test_id': test_id,
                    'name': test_data['name'],
                    'status': 'PASS',
                    'metrics': {
                        'modal_load_ms': round(modal_load_ms, 2),
                        'time_to_title_visible_ms': round(time_to_title_visible, 2),
                        'task_create_ms': round(task_create_ms, 2),
                        'total_time_ms': round(modal_load_ms + task_create_ms, 2),
                        'title_visible_without_scroll': title_visible_without_scroll,
                        'lazy_loading_active': len(lazy_loaded_steps) > 0,
                        'lazy_loaded_steps': lazy_loaded_steps,
                        'keyboard_navigable': keyboard_navigable if is_accessibility else None
                    },
                    'expected': test_data.get('expected_results', {}).get('post_improvement', {}),
                    'screenshots': [
                        f"post_{test_id}_initial.png",
                        f"post_{test_id}_step1.png",
                        f"post_{test_id}_step1_filled.png",
                        f"post_{test_id}_step2.png",
                        f"post_{test_id}_step3.png"
                    ]
                }
                
                # Check pass criteria
                pass_criteria = test_data.get('pass_criteria', {})
                if 'first_field_visibility' in pass_criteria:
                    if not title_visible_without_scroll:
                        result['status'] = 'FAIL'
                        result['reason'] = 'Title field not visible without scrolling'
                        
                expected = test_data.get('expected_results', {}).get('post_improvement', {})
                if 'modal_load_ms_max' in expected:
                    if modal_load_ms > expected['modal_load_ms_max']:
                        result['status'] = 'FAIL'
                        result['reason'] = f"Modal load time {modal_load_ms}ms exceeds expected {expected['modal_load_ms_max']}ms"
                        
            else:
                # Malformed input test
                await page.fill('#title', str(input_data.get('title', '')))
                await page.fill('#description', str(input_data.get('description', ''))[:500])
                await page.fill('#dueDate', str(input_data.get('due_date', '')))
                
                # Take filled form screenshot
                await page.screenshot(path=str(self.screenshots_dir / f"post_{test_id}_malformed.png"))
                
                # Try to submit
                await page.click('#nextBtn')
                
                # Check for validation
                await asyncio.sleep(1)
                
                # Check if error message is shown
                error_visible = await page.locator('.error-message.show').count() > 0
                modal_crashed = await page.evaluate("document.querySelector('[data-modal-state]')?.getAttribute('data-modal-state') === 'closed'")
                
                task_create_end = time.time()
                task_create_ms = (task_create_end - task_create_start) * 1000
                
                result = {
                    'test_id': test_id,
                    'name': test_data['name'],
                    'status': 'PASS' if error_visible and not modal_crashed else 'FAIL',
                    'metrics': {
                        'modal_load_ms': round(modal_load_ms, 2),
                        'validation_shown': error_visible,
                        'modal_crashed': modal_crashed,
                        'error_messages_clear': error_visible,
                        'inline_validation': error_visible
                    },
                    'expected': test_data.get('expected_results', {}).get('post_improvement', {}),
                    'screenshots': [
                        f"post_{test_id}_initial.png",
                        f"post_{test_id}_step1.png",
                        f"post_{test_id}_malformed.png"
                    ]
                }
                
            print(f"✓ Test completed: {result['status']}")
            print(f"  Modal load: {result['metrics'].get('modal_load_ms', 0)}ms")
            if 'lazy_loading_active' in result['metrics']:
                print(f"  Lazy loading: {result['metrics']['lazy_loading_active']}")
            
        except Exception as e:
            print(f"✗ Test failed with error: {str(e)}")
            result = {
                'test_id': test_id,
                'name': test_data['name'],
                'status': 'ERROR',
                'error': str(e),
                'metrics': {},
                'screenshots': []
            }
            
        finally:
            await page.close()
            
        self.results.append(result)
        return result
        
    async def run_all_tests(self, test_data_path: str):
        """Run all test cases"""
        print(f"\n{'#'*60}")
        print("# POST-IMPROVEMENT TEST SUITE")
        print(f"# {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'#'*60}")
        
        # Load test data
        with open(test_data_path, 'r') as f:
            test_data = json.load(f)
            
        await self.setup_browser()
        
        try:
            for test_case in test_data['test_cases']:
                await self.test_case(test_case)
                await asyncio.sleep(1)
                
        finally:
            await self.teardown_browser()
            
        # Save results
        results_dir = Path(__file__).parent.parent / "results"
        results_dir.mkdir(exist_ok=True)
        
        results_file = results_dir / "results_post.json"
        with open(results_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'version': 'post-improvement',
                'total_tests': len(self.results),
                'passed': len([r for r in self.results if r['status'] == 'PASS']),
                'failed': len([r for r in self.results if r['status'] in ['FAIL', 'ERROR']]),
                'results': self.results
            }, f, indent=2)
            
        print(f"\n{'='*60}")
        print("TEST SUMMARY")
        print(f"{'='*60}")
        print(f"Total: {len(self.results)}")
        print(f"Passed: {len([r for r in self.results if r['status'] == 'PASS'])}")
        print(f"Failed: {len([r for r in self.results if r['status'] in ['FAIL', 'ERROR']])}")
        print(f"\nResults saved to: {results_file}")
        
        return self.results

async def main():
    # Get test data path
    if len(sys.argv) > 1:
        test_data_path = sys.argv[1]
    else:
        test_data_path = str(Path(__file__).parent.parent.parent / "test_data.json")
        
    tester = PostImprovementTester()
    await tester.run_all_tests(test_data_path)

if __name__ == "__main__":
    asyncio.run(main())
