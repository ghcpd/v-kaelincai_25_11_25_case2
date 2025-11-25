#!/usr/bin/env python3
"""
Minimal pytest test to verify setup
"""

import pytest
import json
from pathlib import Path


def test_json_data_exists():
    """Test that test_data.json exists and is valid"""
    # Use absolute path or relative from workspace
    import os
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    test_data_path = Path(workspace_dir) / "test_data.json"
    assert test_data_path.exists(), f"test_data.json not found at {test_data_path}"
    
    with open(test_data_path) as f:
        data = json.load(f)
    
    assert 'test_cases' in data
    assert len(data['test_cases']) >= 3
    print(f"✓ Found {len(data['test_cases'])} test cases")


def test_project_files_exist():
    """Test that project files exist"""
    import os
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    
    project_dirs = [
        Path(workspace_dir) / "Project_A_PreImprove_UI" / "src",
        Path(workspace_dir) / "Project_A_PreImprove_UI" / "server",
        Path(workspace_dir) / "Project_B_PostImprove_UI" / "src",
        Path(workspace_dir) / "Project_B_PostImprove_UI" / "server",
    ]
    
    for dir_path in project_dirs:
        assert dir_path.exists(), f"Directory not found: {dir_path}"
    
    print(f"✓ All {len(project_dirs)} project directories exist")


def test_html_files():
    """Test that HTML files exist"""
    import os
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    
    html_files = [
        Path(workspace_dir) / "Project_A_PreImprove_UI" / "src" / "index.html",
        Path(workspace_dir) / "Project_B_PostImprove_UI" / "src" / "index.html",
    ]
    
    for html_file in html_files:
        assert html_file.exists(), f"HTML file not found: {html_file}"
        with open(html_file, encoding='utf-8', errors='ignore') as f:
            content = f.read()
            assert len(content) > 100, f"HTML file appears empty: {html_file}"
    
    print(f"✓ All {len(html_files)} HTML files exist and contain content")


def test_javascript_files():
    """Test that JavaScript files exist"""
    import os
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    
    js_files = [
        Path(workspace_dir) / "Project_A_PreImprove_UI" / "src" / "modal.js",
        Path(workspace_dir) / "Project_B_PostImprove_UI" / "src" / "wizard.js",
    ]
    
    for js_file in js_files:
        assert js_file.exists(), f"JS file not found: {js_file}"
        with open(js_file) as f:
            content = f.read()
            assert len(content) > 100, f"JS file appears empty: {js_file}"
    
    print(f"✓ All {len(js_files)} JavaScript files exist and contain content")


def test_test_cases_defined():
    """Test that test cases have required fields"""
    import os
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    test_data_path = Path(workspace_dir) / "test_data.json"
    
    with open(test_data_path) as f:
        data = json.load(f)
    
    required_cases = ['TC_001_normal_case', 'TC_002_heavy_data_case', 'TC_003_slow_network_case']
    
    for case_id in required_cases:
        case = next((tc for tc in data['test_cases'] if tc['id'] == case_id), None)
        assert case is not None, f"Test case {case_id} not found"
        
        # Check required fields
        assert 'input' in case
        assert 'title' in case['input']
        assert 'due_date' in case['input']
        assert 'simulated_env' in case
        assert 'expected_results' in case
    
    print(f"✓ All {len(required_cases)} required test cases are defined correctly")


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
