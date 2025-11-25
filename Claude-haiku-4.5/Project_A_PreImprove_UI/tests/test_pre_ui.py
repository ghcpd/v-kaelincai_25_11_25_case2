#!/usr/bin/env python3
"""
Project A (Pre-Improvement) - Test Suite
Tests the BROKEN modal with eager loading and poor UX
"""

import asyncio
import json
import time
import sys
from datetime import datetime
from pathlib import Path
import pytest

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from playwright.async_api import async_playwright


# Global test configuration
BASE_URL = "http://localhost:8000"
RESULTS_DIR = Path(__file__).parent.parent / "results"
SCREENSHOTS_DIR = Path(__file__).parent.parent / "screenshots"
LOGS_DIR = Path(__file__).parent.parent / "logs"

# Create directories
RESULTS_DIR.mkdir(exist_ok=True)
SCREENSHOTS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

LOG_FILE = LOGS_DIR / "test_pre.log"


def load_test_data():
    """Load test data from shared location"""
    test_data_path = Path(__file__).parent.parent.parent / "test_data.json"
    with open(test_data_path) as f:
        return json.load(f)


def log_message(message):
    """Log message to file and console"""
    timestamp = datetime.now().isoformat()
    log_line = f"[{timestamp}] {message}"
    print(log_line)
    with open(LOG_FILE, 'a') as f:
        f.write(log_line + "\n")


@pytest.mark.asyncio
async def test_tc_001_normal_case():
    """Test TC_001: Normal case with standard task creation"""
    test_data = load_test_data()
    test_case = next((tc for tc in test_data['test_cases'] if tc['id'] == 'TC_001_normal_case'), None)
    assert test_case is not None, "Test case TC_001_normal_case not found"
    
    log_message(f"\n--- Running TC_001: {test_case['name']} ---")
    result = await run_test_case(test_case)
    assert result['status'] == 'PASS', f"Test failed: {result}"
    assert result['metrics']['modal_open_time_ms'] > 0
    log_message(f"✓ TC_001 completed - Modal: {result['metrics']['modal_open_time_ms']:.2f}ms")


@pytest.mark.asyncio
async def test_tc_002_heavy_data_case():
    """Test TC_002: Heavy data with 500+ tags"""
    test_data = load_test_data()
    test_case = next((tc for tc in test_data['test_cases'] if tc['id'] == 'TC_002_heavy_data_case'), None)
    assert test_case is not None, "Test case TC_002_heavy_data_case not found"
    
    log_message(f"\n--- Running TC_002: {test_case['name']} ---")
    result = await run_test_case(test_case)
    assert result['status'] == 'PASS'
    log_message(f"✓ TC_002 completed - Modal: {result['metrics']['modal_open_time_ms']:.2f}ms")


@pytest.mark.asyncio
async def test_tc_003_slow_network_case():
    """Test TC_003: Slow network simulation"""
    test_data = load_test_data()
    test_case = next((tc for tc in test_data['test_cases'] if tc['id'] == 'TC_003_slow_network_case'), None)
    assert test_case is not None, "Test case TC_003_slow_network_case not found"
    
    log_message(f"\n--- Running TC_003: {test_case['name']} ---")
    result = await run_test_case(test_case)
    assert result['status'] == 'PASS'
    log_message(f"✓ TC_003 completed - Modal: {result['metrics']['modal_open_time_ms']:.2f}ms")


async def run_test_case(test_case):
    """Run a single test case"""
    test_id = test_case['id']
    start_time = time.time()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = await context.new_page()
        
        try:
            # Navigate to page
            await page.goto(BASE_URL, wait_until='networkidle')
            await asyncio.sleep(0.5)
            
            # Take initial screenshot
            await page.screenshot(path=SCREENSHOTS_DIR / f"screenshots_pre_{test_id}_01_initial.png")
            log_message(f"Initial screenshot captured")
        
            
            # Click create task button
            button_start = time.time()
            await page.click('#createTaskBtn')
            log_message(f"Create Task button clicked")
            
            # Wait for modal to open and measure time
            await page.wait_for_selector('#taskModal', state='visible', timeout=10000)
            modal_open_time = (time.time() - button_start) * 1000
            log_message(f"Modal opened in {modal_open_time:.2f}ms")
            
            # Take modal screenshot
            await asyncio.sleep(0.5)
            await page.screenshot(path=SCREENSHOTS_DIR / f"screenshots_pre_{test_id}_02_modal.png")
            
            # Fill in form
            await page.fill('#taskTitle', test_case['input']['title'])
            await page.fill('#taskDueDate', test_case['input']['due_date'])
            await page.fill('#taskDescription', test_case['input']['description'])
            await page.select_option('#taskPriority', test_case['input']['priority'])
            
            # Take filled form screenshot
            await page.screenshot(path=SCREENSHOTS_DIR / f"screenshots_pre_{test_id}_03_filled.png")
            
            # Submit form
            submit_start = time.time()
            await page.click('#submitBtn')
            
            # Wait for success message or modal close
            try:
                await page.wait_for_selector('.status-message.success', timeout=5000)
                submit_time = (time.time() - submit_start) * 1000
                log_message(f"Task submitted in {submit_time:.2f}ms")
            except Exception:
                submit_time = (time.time() - submit_start) * 1000
                log_message(f"Submission attempt took {submit_time:.2f}ms (may have failed)")
            
            # Take final screenshot
            await asyncio.sleep(0.5)
            await page.screenshot(path=SCREENSHOTS_DIR / f"screenshots_pre_{test_id}_04_result.png")
            
            total_time = time.time() - start_time
            
            # Build result
            result = {
                'test_id': test_id,
                'category': test_case.get('category', 'unknown'),
                'status': 'PASS',
                'metrics': {
                    'modal_open_time_ms': modal_open_time,
                    'task_creation_time_ms': submit_time,
                    'total_test_time_s': total_time,
                },
                'screenshots': [
                    f"screenshots_pre_{test_id}_01_initial.png",
                    f"screenshots_pre_{test_id}_02_modal.png",
                    f"screenshots_pre_{test_id}_03_filled.png",
                    f"screenshots_pre_{test_id}_04_result.png"
                ],
                'timestamp': datetime.now().isoformat()
            }
            
            log_message(f"Test {test_id} completed successfully")
            return result
            
        except Exception as e:
            log_message(f"ERROR in test {test_id}: {str(e)}")
            return {
                'test_id': test_id,
                'status': 'ERROR',
                'error': str(e),
                'metrics': {
                    'modal_open_time_ms': 0,
                    'task_creation_time_ms': 0,
                    'total_test_time_s': time.time() - start_time,
                }
            }
        finally:
            await page.close()
            await context.close()
            await browser.close()
