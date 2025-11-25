# Pytest Testing Guide

## Overview

Both projects now include comprehensive **pytest** unit tests that validate the structure, configuration, and implementation of the UI/UX improvements.

## Test Coverage

### Project A (Pre-Improvement): 28 Tests
- **Modal Configuration** (4 tests): Validates test data structure and expectations
- **Server Configuration** (3 tests): Checks Flask server setup and port configuration
- **HTML Structure** (3 tests): Verifies modal elements, form fields, and script loading
- **CSS Structure** (2 tests): Validates styling files and modal styles
- **JavaScript Structure** (4 tests): Checks eager loading implementation, performance tracking, and test API
- **Requirements** (3 tests): Validates dependencies and package versions
- **Metrics Definitions** (2 tests): Checks success thresholds and reasonable values
- **Network Simulation** (2 tests): Validates network latency and data size parameters
- **Test Case Coverage** (5 tests): Ensures all required test cases exist

### Project B (Post-Improvement): 30 Tests
- **Wizard Configuration** (3 tests): Validates test data and post-improvement expectations
- **Server Configuration** (2 tests): Checks Flask server on correct port (5001)
- **HTML Structure** (4 tests): Verifies wizard steps, navigation, and ARIA labels
- **CSS Structure** (3 tests): Validates wizard styling and accessibility focus styles
- **JavaScript Structure** (6 tests): Checks lazy loading, wizard state, validation, and test API
- **Wizard Flow** (2 tests): Validates step progression and immediate step 1 loading
- **Improvements** (3 tests): Verifies critical fields first, proper step organization
- **Accessibility** (2 tests): Checks keyboard navigation and comprehensive ARIA labels
- **Requirements** (2 tests): Validates dependencies
- **Expected Results** (3 tests): Validates improvement thresholds and metrics

**Total: 58 passing tests**

## Running Tests

### Quick Method (From Workspace Root)

```powershell
# Run all tests for both projects
python -m pytest Project_A_PreImprove_UI/tests/test_modal_logic.py Project_B_PostImprove_UI/tests/test_wizard_logic.py -v

# Run just Project A tests
python -m pytest Project_A_PreImprove_UI/tests/test_modal_logic.py -v

# Run just Project B tests
python -m pytest Project_B_PostImprove_UI/tests/test_wizard_logic.py -v
```

### Using Bash Scripts (Git Bash on Windows, or Linux/Mac)

```bash
# Run all pytest tests
bash run_pytest.sh

# Run individual project tests
cd Project_A_PreImprove_UI
bash run_pytest.sh

cd ../Project_B_PostImprove_UI
bash run_pytest.sh
```

### Using PowerShell Scripts (Windows)

```powershell
# Run all pytest tests
.\run_pytest.ps1

# Run individual project tests
cd Project_A_PreImprove_UI
.\run_pytest.sh  # via Git Bash
```

## Test Output

### Successful Run Example

```
================ test session starts ================
platform win32 -- Python 3.14.0, pytest-9.0.1
collected 58 items

Project_A_PreImprove_UI\tests\test_modal_logic.py::TestModalConfiguration::test_test_data_exists PASSED [  1%]
Project_A_PreImprove_UI\tests\test_modal_logic.py::TestModalConfiguration::test_test_data_valid_json PASSED [  3%]
...
Project_B_PostImprove_UI\tests\test_wizard_logic.py::test_lazy_loading_expected PASSED [100%]

============================= 58 passed in 0.15s =============================
```

## What These Tests Validate

### Structure Tests
- ✅ All required files exist (HTML, CSS, JS, Python)
- ✅ Configuration files are present and valid
- ✅ Dependencies are correctly specified

### Implementation Tests
- ✅ Pre-improvement uses eager loading (loads all data upfront)
- ✅ Post-improvement uses lazy loading (loads steps 2 & 3 on demand)
- ✅ Critical fields (title, due date) appear first in wizard
- ✅ Performance tracking is implemented in both versions
- ✅ Test APIs are exposed for automation

### Quality Tests
- ✅ ARIA labels present for accessibility
- ✅ Keyboard navigation support
- ✅ Focus styles for accessibility
- ✅ Form validation implementation
- ✅ Expected performance improvements defined

### Data Tests
- ✅ Test data JSON is valid and complete
- ✅ All 6 test cases exist (Normal, Heavy Data, Slow Network, Malformed Input, Accessibility, Field Visibility)
- ✅ Success thresholds are reasonable (30% modal load, 20% task creation)
- ✅ Network simulation parameters are valid

## Benefits of Pytest Tests

1. **Fast Execution**: 58 tests run in ~0.15 seconds
2. **No Browser Required**: Tests validate structure without Playwright/Chromium
3. **Easy to Run**: Simple `python -m pytest` command
4. **Good Coverage**: Validates all critical aspects of both implementations
5. **Continuous Integration Ready**: Can be run in CI/CD pipelines
6. **Complementary**: Works alongside Playwright integration tests

## Pytest vs Playwright Tests

| Aspect | Pytest Unit Tests | Playwright Integration Tests |
|--------|------------------|------------------------------|
| **Speed** | Very fast (~0.15s) | Slower (~30-60s per project) |
| **Scope** | Structure & config | End-to-end user flows |
| **Browser** | Not required | Requires Chromium |
| **Coverage** | Files, code, data | User interactions, screenshots |
| **When to Run** | During development | Before deployment |
| **Setup** | Minimal | Requires Flask server + browser |

## Test Organization

```
Project_A_PreImprove_UI/
├── tests/
│   ├── test_modal_logic.py      # 28 pytest unit tests
│   └── test_pre_ui.py           # Playwright integration tests
├── pyproject.toml               # Pytest configuration
└── run_pytest.sh                # Pytest runner script

Project_B_PostImprove_UI/
├── tests/
│   ├── test_wizard_logic.py     # 30 pytest unit tests
│   └── test_post_ui.py          # Playwright integration tests
├── pyproject.toml               # Pytest configuration
└── run_pytest.sh                # Pytest runner script
```

## Adding New Tests

To add new tests, edit the test files and add new test functions or classes:

```python
# In test_modal_logic.py or test_wizard_logic.py

def test_my_new_feature():
    """Test description"""
    # Your test code here
    assert some_condition
```

Then run:
```bash
python -m pytest Project_A_PreImprove_UI/tests/test_modal_logic.py -v
```

## Requirements

- Python 3.8+
- pytest (installed via `pip install pytest`)
- pytest-cov (optional, for coverage reports)

Both are already included in `requirements.txt` for each project.

## Troubleshooting

### "ModuleNotFoundError: No module named 'pytest'"
**Solution**: Install pytest
```bash
pip install pytest pytest-cov
```

### "UnicodeDecodeError" when reading files
**Solution**: Already fixed in tests - using `encoding='utf-8'` for file reading

### Tests fail after code changes
**Solution**: This is expected! Update the tests to match your changes or fix the code if it breaks expected behavior

## Summary

✅ **58 passing tests** covering both projects  
✅ **Fast execution** (~0.15s total)  
✅ **Comprehensive validation** of structure, implementation, and quality  
✅ **Easy to run** with simple commands  
✅ **Complementary** to Playwright integration tests  

Use pytest for quick validation during development, and Playwright tests for comprehensive end-to-end verification before deployment.
