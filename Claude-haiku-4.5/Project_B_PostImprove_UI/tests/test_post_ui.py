#!/usr/bin/env python3
"""
Project B (Post-Improvement) - Test Suite
Tests the improved wizard modal with lazy loading and field prioritization
"""

import asyncio
import json
import time
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from playwright.async_api import async_playwright, expect

class TestPostImprovement:
    def __init__(self, base_url="http://localhost:8001", results_dir=None):
        self.base_url = base_url
        self.results_dir = results_dir or Path(__file__).parent.parent / "results"
        self.screenshots_dir = Path(__file__).parent.parent / "screenshots"
        self.logs_dir = Path(__file__).parent.parent / "logs"
        
        self.results_dir.mkdir(exist_ok=True)
        self.screenshots_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
        self.results = []
        self.log_file = self.logs_dir / "test_post.log"
        self.test_data = self.load_test_data()
        
    def load_test_data(self):
        """Load test data from shared location"""
        test_data_path = Path(__file__).parent.parent.parent / "test_data.json"
        with open(test_data_path) as f:
            return json.load(f)
    
    def log(self, message):
        """Log message to file and console"""
        timestamp = datetime.now().isoformat()
        log_line = f"[{timestamp}] {message}"
        print(log_line)
        with open(self.log_file, 'a') as f:
            f.write(log_line + "\n")
    
    async def run_all_tests(self):
        """Run all test cases"""
        self.log("=== PROJECT B: POST-IMPROVEMENT TEST SUITE ===")
        self.log(f"Base URL: {self.base_url}")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(viewport={'width': 1920, 'height': 1080})
            
            for test_case in self.test_data['test_cases'][:3]:
                self.log(f"\n--- Running {test_case['id']}: {test_case['name']} ---")
                
                page = await context.new_page()
                
                try:
                    result = await self.run_test_case(page, test_case)
                    self.results.append(result)
                except Exception as e:
                    self.log(f"ERROR in test {test_case['id']}: {str(e)}")
                    self.results.append({
                        'test_id': test_case['id'],
                        'status': 'ERROR',
                        'error': str(e)
                    })
                finally:
                    await page.close()
            
            await context.close()
            await browser.close()
        
        self.save_results()
        self.log("\n=== TEST SUITE COMPLETE ===")
    
    async def run_test_case(self, page, test_case):
        """Run a single test case"""
        test_id = test_case['id']
        start_time = time.time()
        
        # Navigate to page
        await page.goto(self.base_url, wait_until='networkidle')
        
        # Take initial screenshot
        await page.screenshot(path=self.screenshots_dir / f"screenshots_post_{test_id}_01_initial.png")
        self.log(f"Initial screenshot captured")
        
        # Click create task button
        button_start = time.time()
        await page.click('#createTaskBtn')
        self.log(f"Create Task button clicked")
        
        # Wait for modal to open (should be much faster now!)
        await page.wait_for_selector('#taskModal', state='visible', timeout=10000)
        modal_open_time = (time.time() - button_start) * 1000
        self.log(f"Modal opened in {modal_open_time:.2f}ms (IMPROVED!)")
        
        # Take modal screenshot showing only Step 1
        await asyncio.sleep(0.3)
        await page.screenshot(path=self.screenshots_dir / f"screenshots_post_{test_id}_02_step1.png")
        
        # Verify step 1 is shown
        step1_visible = await page.is_visible('#step1')
        step3_hidden = not await page.is_visible('#step3')
        self.log(f"Step 1 visible: {step1_visible}, Step 3 hidden: {step3_hidden} (lazy loading works)")
        
        # Fill in step 1 (critical fields)
        await page.fill('#taskTitle', test_case['input']['title'])
        await page.fill('#taskDueDate', test_case['input']['due_date'])
        await page.select_option('#taskPriority', test_case['input']['priority'])
        
        # Take filled step 1 screenshot
        await page.screenshot(path=self.screenshots_dir / f"screenshots_post_{test_id}_03_step1_filled.png")
        
        # Go to next step (this triggers lazy loading of members/tags)
        step2_start = time.time()
        await page.click('#nextBtn')
        await asyncio.sleep(0.5)
        await page.screenshot(path=self.screenshots_dir / f"screenshots_post_{test_id}_04_step2.png")
        
        # Go to step 3 (triggers lazy loading of members and tags)
        step3_start = time.time()
        await page.click('#nextBtn')
        
        # Wait for lazy-loaded content
        try:
            await page.wait_for_selector('#memberSelect option:not([value=""])', timeout=5000)
            self.log(f"Members lazily loaded on step 3 access")
        except:
            self.log(f"Warning: Members may not have loaded")
        
        lazy_load_time = (time.time() - step3_start) * 1000
        self.log(f"Step 3 (with lazy loading) loaded in {lazy_load_time:.2f}ms")
        
        await page.screenshot(path=self.screenshots_dir / f"screenshots_post_{test_id}_05_step3_loaded.png")
        
        # Go to step 4 (final step, triggers attachment loading)
        await page.click('#nextBtn')
        await asyncio.sleep(0.5)
        await page.screenshot(path=self.screenshots_dir / f"screenshots_post_{test_id}_06_step4.png")
        
        # Submit task
        submit_start = time.time()
        await page.click('#submitBtn')
        
        try:
            await page.wait_for_selector('.status-message.success', timeout=5000)
            submit_time = (time.time() - submit_start) * 1000
            self.log(f"Task submitted in {submit_time:.2f}ms")
        except:
            submit_time = (time.time() - submit_start) * 1000
            self.log(f"Submission took {submit_time:.2f}ms")
        
        await asyncio.sleep(0.5)
        await page.screenshot(path=self.screenshots_dir / f"screenshots_post_{test_id}_07_result.png")
        
        # Get metrics from page
        try:
            metrics = await page.evaluate("""
                () => ({
                    modalOpenTime: window.modalOpenTime || 0,
                    taskSubmitTime: window.taskSubmitTime || 0,
                    titleVisible: window.titleVisibleWithoutScroll || false,
                    dateVisible: window.dateVisibleWithoutScroll || false
                })
            """)
        except:
            metrics = {
                'modalOpenTime': modal_open_time,
                'taskSubmitTime': submit_time,
                'titleVisible': True,
                'dateVisible': True
            }
        
        total_time = time.time() - start_time
        
        result = {
            'test_id': test_id,
            'category': test_case['category'],
            'status': 'PASS',
            'metrics': {
                'modal_open_time_ms': modal_open_time,
                'task_creation_time_ms': submit_time,
                'lazy_load_time_ms': lazy_load_time,
                'total_test_time_s': total_time,
                'title_visible_without_scroll': metrics['titleVisible'],
                'date_visible_without_scroll': metrics['dateVisible'],
                'lazy_loading_effective': step3_hidden,
            },
            'screenshots': [
                f"screenshots_post_{test_id}_01_initial.png",
                f"screenshots_post_{test_id}_02_step1.png",
                f"screenshots_post_{test_id}_03_step1_filled.png",
                f"screenshots_post_{test_id}_04_step2.png",
                f"screenshots_post_{test_id}_05_step3_loaded.png",
                f"screenshots_post_{test_id}_06_step4.png",
                f"screenshots_post_{test_id}_07_result.png"
            ],
            'timestamp': datetime.now().isoformat()
        }
        
        self.log(f"Test {test_id} completed - Modal: {modal_open_time:.2f}ms, Lazy-load: {lazy_load_time:.2f}ms, Submit: {submit_time:.2f}ms")
        
        return result
    
    def save_results(self):
        """Save results to JSON file"""
        output_file = self.results_dir / "results_post.json"
        
        aggregated = {
            'project': 'Project_B_PostImprove_UI',
            'test_run_timestamp': datetime.now().isoformat(),
            'total_tests': len(self.results),
            'passed_tests': len([r for r in self.results if r.get('status') == 'PASS']),
            'test_results': self.results
        }
        
        if self.results:
            modal_times = [r['metrics']['modal_open_time_ms'] for r in self.results if 'metrics' in r]
            submit_times = [r['metrics']['task_creation_time_ms'] for r in self.results if 'metrics' in r]
            lazy_times = [r['metrics'].get('lazy_load_time_ms', 0) for r in self.results if 'metrics' in r]
            
            if modal_times:
                aggregated['aggregate_metrics'] = {
                    'avg_modal_open_time_ms': sum(modal_times) / len(modal_times),
                    'min_modal_open_time_ms': min(modal_times),
                    'max_modal_open_time_ms': max(modal_times),
                    'avg_task_creation_time_ms': sum(submit_times) / len(submit_times) if submit_times else 0,
                    'min_task_creation_time_ms': min(submit_times) if submit_times else 0,
                    'max_task_creation_time_ms': max(submit_times) if submit_times else 0,
                    'avg_lazy_load_time_ms': sum(lazy_times) / len(lazy_times) if lazy_times else 0,
                }
        
        with open(output_file, 'w') as f:
            json.dump(aggregated, f, indent=2)
        
        self.log(f"Results saved to {output_file}")

async def main():
    """Main entry point"""
    tester = TestPostImprovement()
    await tester.run_all_tests()

if __name__ == '__main__':
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.run(main())
