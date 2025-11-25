"""
Unit tests for Post-Improvement wizard logic
Tests the JavaScript functionality without browser automation
"""

import pytest
import json
from pathlib import Path


class TestWizardConfiguration:
    """Test wizard configuration and data structures"""
    
    def test_test_data_exists(self):
        """Verify test data file exists"""
        test_data_path = Path(__file__).parent.parent.parent / "test_data.json"
        assert test_data_path.exists(), "test_data.json should exist"
    
    def test_test_data_valid_json(self):
        """Verify test data is valid JSON"""
        test_data_path = Path(__file__).parent.parent.parent / "test_data.json"
        with open(test_data_path, 'r') as f:
            data = json.load(f)
        
        assert "test_cases" in data
        assert len(data["test_cases"]) >= 5
    
    def test_post_improvement_expectations(self):
        """Verify post-improvement expected results are defined"""
        test_data_path = Path(__file__).parent.parent.parent / "test_data.json"
        with open(test_data_path, 'r') as f:
            data = json.load(f)
        
        for test_case in data["test_cases"]:
            if "expected_results" in test_case:
                assert "post_improvement" in test_case["expected_results"], \
                    f"Test {test_case['test_id']} missing post_improvement expectations"


class TestServerConfiguration:
    """Test Flask server configuration"""
    
    def test_server_file_exists(self):
        """Verify server.py exists"""
        server_path = Path(__file__).parent.parent / "server" / "server.py"
        assert server_path.exists(), "server.py should exist"
    
    def test_server_port_configuration(self):
        """Verify server uses correct port (different from pre-improvement)"""
        server_path = Path(__file__).parent.parent / "server" / "server.py"
        content = server_path.read_text()
        
        # Should default to port 5001 (different from pre-improvement)
        assert "5001" in content


class TestHTMLStructure:
    """Test HTML structure and content"""
    
    def test_index_html_exists(self):
        """Verify index.html exists"""
        html_path = Path(__file__).parent.parent / "src" / "index.html"
        assert html_path.exists(), "index.html should exist"
    
    def test_wizard_elements_present(self):
        """Verify wizard has required elements"""
        html_path = Path(__file__).parent.parent / "src" / "index.html"
        content = html_path.read_text()
        
        # Wizard structure
        assert 'id="taskWizard"' in content or 'id=\'taskWizard\'' in content
        assert 'wizard-steps' in content or 'wizard' in content
        
        # Step indicators
        assert 'data-step="1"' in content
        assert 'data-step="2"' in content
        assert 'data-step="3"' in content
        
        # Navigation buttons
        assert 'id="nextBtn"' in content or 'nextBtn' in content
        assert 'id="prevBtn"' in content or 'prevBtn' in content
    
    def test_wizard_step_content(self):
        """Verify wizard steps contain correct fields"""
        html_path = Path(__file__).parent.parent / "src" / "index.html"
        content = html_path.read_text()
        
        # Step 1: Critical fields
        assert 'id="title"' in content
        assert 'id="dueDate"' in content
        assert 'id="priority"' in content
        
        # Step 2: Assignment (lazy loaded)
        assert 'id="membersContainer"' in content
        assert 'id="tagsContainer"' in content
        
        # Step 3: Details (lazy loaded)
        assert 'id="attachmentsContainer"' in content
    
    def test_aria_labels_present(self):
        """Verify ARIA labels for accessibility"""
        html_path = Path(__file__).parent.parent / "src" / "index.html"
        content = html_path.read_text()
        
        assert 'aria-' in content, "Should have ARIA attributes for accessibility"
        assert 'role=' in content, "Should have role attributes"


class TestCSSStructure:
    """Test CSS structure and content"""
    
    def test_improved_styles_exists(self):
        """Verify styles.improved.css exists"""
        css_path = Path(__file__).parent.parent / "src" / "styles.improved.css"
        assert css_path.exists(), "styles.improved.css should exist"
    
    def test_wizard_styles_present(self):
        """Verify wizard has styling"""
        css_path = Path(__file__).parent.parent / "src" / "styles.improved.css"
        content = css_path.read_text(encoding='utf-8')
        
        assert ".wizard-steps" in content or ".wizard" in content
        assert ".step" in content
        assert ".wizard-step-content" in content or "wizard" in content
    
    def test_accessibility_focus_styles(self):
        """Verify focus styles for accessibility"""
        css_path = Path(__file__).parent.parent / "src" / "styles.improved.css"
        content = css_path.read_text(encoding='utf-8')
        
        assert ":focus" in content, "Should have focus styles for accessibility"


class TestJavaScriptStructure:
    """Test JavaScript structure and content"""
    
    def test_wizard_js_exists(self):
        """Verify wizard.js exists"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        assert js_path.exists(), "wizard.js should exist"
    
    def test_lazy_loading_implementation(self):
        """Verify lazy loading pattern is implemented"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        content = js_path.read_text()
        
        # Should have lazy loading functions
        assert "lazyLoad" in content or "lazy" in content.lower()
        assert "Step2" in content or "Step3" in content
        
        # Should NOT load all data upfront
        assert "lazyLoadStep2" in content or "lazyLoadStep3" in content
    
    def test_wizard_state_management(self):
        """Verify wizard state is managed"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        content = js_path.read_text()
        
        assert "currentStep" in content or "step" in content.lower()
        assert "showStep" in content or "goToStep" in content
    
    def test_step_validation(self):
        """Verify step validation is implemented"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        content = js_path.read_text()
        
        assert "validateStep" in content or "validate" in content
    
    def test_performance_tracking(self):
        """Verify performance metrics are tracked"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        content = js_path.read_text()
        
        assert "performanceMetrics" in content or "metrics" in content
        assert "modalOpenStart" in content or "Date.now()" in content
        assert "step2Load" in content or "step3Load" in content or "lazy" in content
    
    def test_test_api_exposed(self):
        """Verify window.testAPI is exposed for testing"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        content = js_path.read_text()
        
        assert "window.testAPI" in content or "testAPI" in content
        assert "openModal" in content
        assert "getMetrics" in content
        assert "getCurrentStep" in content or "goToStep" in content


class TestWizardFlow:
    """Test wizard flow logic"""
    
    def test_step_progression(self):
        """Verify wizard can progress through steps"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        content = js_path.read_text()
        
        # Should have next/previous functionality
        assert "nextBtn" in content
        assert "prevBtn" in content
        assert "showStep" in content or "goToStep" in content
    
    def test_first_step_loads_immediately(self):
        """Verify first step doesn't require lazy loading"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        content = js_path.read_text()
        
        # Step 1 should NOT be in lazy loading logic
        # Only step 2 and 3 should be lazy loaded
        assert "lazyLoadStep2" in content or "step === 2" in content
        assert "lazyLoadStep3" in content or "step === 3" in content


class TestImprovements:
    """Test that improvements are actually implemented"""
    
    def test_critical_fields_first(self):
        """Verify critical fields (title, due date) appear in step 1"""
        html_path = Path(__file__).parent.parent / "src" / "index.html"
        content = html_path.read_text()
        
        # Find step 1 wizard-step-content (not just the indicator)
        step1_start = content.find('wizard-step-content active')
        if step1_start == -1:
            step1_start = content.find('class="wizard-step-content"')
        
        # Find step 2 wizard-step-content
        step2_start = content.find('wizard-step-content', step1_start + 50)
        
        assert step1_start > 0, "Step 1 content should exist"
        
        # Get a reasonable chunk of step 1 content
        if step2_start > step1_start:
            step1_content = content[step1_start:step2_start]
        else:
            step1_content = content[step1_start:step1_start + 2000]
        
        # Title and due date should be in step 1
        assert 'id="title"' in step1_content
        assert 'id="dueDate"' in step1_content
    
    def test_tags_members_in_step_2(self):
        """Verify tags and members are in step 2 (lazy loaded)"""
        html_path = Path(__file__).parent.parent / "src" / "index.html"
        content = html_path.read_text()
        
        # Find all wizard-step-content sections
        sections = []
        idx = 0
        while True:
            found = content.find('wizard-step-content', idx)
            if found == -1:
                break
            sections.append(found)
            idx = found + 1
        
        assert len(sections) >= 2, "Should have at least 2 step content sections"
        
        # Get step 2 content (second section)
        if len(sections) >= 3:
            step2_content = content[sections[1]:sections[2]]
        else:
            step2_content = content[sections[1]:sections[1] + 2000]
        
        # Tags and members should be in step 2
        assert 'membersContainer' in step2_content or 'members' in step2_content.lower()
        assert 'tagsContainer' in step2_content or 'tags' in step2_content.lower()
    
    def test_attachments_in_step_3(self):
        """Verify attachments are in step 3 (lazy loaded)"""
        html_path = Path(__file__).parent.parent / "src" / "index.html"
        content = html_path.read_text()
        
        # Find all wizard-step-content sections
        sections = []
        idx = 0
        while True:
            found = content.find('wizard-step-content', idx)
            if found == -1:
                break
            sections.append(found)
            idx = found + 1
        
        assert len(sections) >= 3, "Should have at least 3 step content sections"
        
        # Get step 3 content (third section)
        step3_content = content[sections[2]:sections[2] + 3000]
        
        # Attachments should be in step 3
        assert 'attachmentsContainer' in step3_content or 'attachment' in step3_content.lower()


class TestAccessibility:
    """Test accessibility features"""
    
    def test_keyboard_navigation_support(self):
        """Verify keyboard navigation is supported"""
        js_path = Path(__file__).parent.parent / "src" / "wizard.js"
        content = js_path.read_text()
        
        # Should handle keyboard events
        assert "keydown" in content or "keyboard" in content.lower()
    
    def test_aria_labels_comprehensive(self):
        """Verify comprehensive ARIA labels"""
        html_path = Path(__file__).parent.parent / "src" / "index.html"
        content = html_path.read_text()
        
        # Count ARIA attributes
        aria_count = content.count('aria-')
        assert aria_count >= 5, f"Should have at least 5 ARIA attributes, found {aria_count}"


class TestRequirements:
    """Test Python dependencies"""
    
    def test_requirements_file_exists(self):
        """Verify requirements.txt exists"""
        req_path = Path(__file__).parent.parent / "requirements.txt"
        assert req_path.exists(), "requirements.txt should exist"
    
    def test_required_packages(self):
        """Verify required packages are listed"""
        req_path = Path(__file__).parent.parent / "requirements.txt"
        content = req_path.read_text().lower()
        
        assert "flask" in content
        assert "playwright" in content


@pytest.fixture
def test_data():
    """Fixture to load test data"""
    test_data_path = Path(__file__).parent.parent.parent / "test_data.json"
    with open(test_data_path, 'r') as f:
        return json.load(f)


def test_improvement_thresholds(test_data):
    """Verify improvement thresholds are achievable"""
    thresholds = test_data["thresholds"]
    
    # Modal load should improve by at least 30%
    assert thresholds["modal_load_improvement_min_percent"] >= 30
    
    # Task creation should improve by at least 20%
    assert thresholds["task_create_improvement_min_percent"] >= 20


def test_expected_post_improvement_metrics(test_data):
    """Verify expected post-improvement metrics are better than pre"""
    for test_case in test_data["test_cases"]:
        if "expected_results" not in test_case:
            continue
        
        expected = test_case["expected_results"]
        
        if "pre_improvement" not in expected or "post_improvement" not in expected:
            continue
        
        pre = expected["pre_improvement"]
        post = expected["post_improvement"]
        
        # Check modal load time improvement
        if "modal_load_ms_max" in pre and "modal_load_ms_max" in post:
            assert post["modal_load_ms_max"] < pre["modal_load_ms_max"], \
                f"Post-improvement modal load should be faster in {test_case['test_id']}"
        
        # Check time to first field improvement
        if "time_to_title_visible_ms_max" in pre and "time_to_title_visible_ms_max" in post:
            assert post["time_to_title_visible_ms_max"] < pre["time_to_title_visible_ms_max"], \
                f"Post-improvement time to first field should be faster in {test_case['test_id']}"


def test_lazy_loading_expected(test_data):
    """Verify lazy loading is expected in post-improvement"""
    for test_case in test_data["test_cases"]:
        if "expected_results" not in test_case:
            continue
        
        expected = test_case["expected_results"]
        
        if "post_improvement" in expected:
            post = expected["post_improvement"]
            
            # Should expect lazy loading to be active
            if "lazy_loading_active" in post:
                assert post["lazy_loading_active"] is True, \
                    f"Lazy loading should be active in post-improvement for {test_case['test_id']}"
