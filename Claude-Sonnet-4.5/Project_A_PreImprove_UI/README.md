# Project A - Pre-Improvement (Eager Loading Modal)

## Overview
This project demonstrates the **pre-improvement** state of a task management platform's "Create Task" modal. It exhibits poor UX patterns:
- **Eager loading**: All tags, members, and attachments load upfront before user can interact
- **Suboptimal field order**: Critical fields (title, due date) are buried below less important fields
- **Slow perceived performance**: Users must wait for all data to load before seeing any form fields

## Project Structure
```
Project_A_PreImprove_UI/
├── src/
│   ├── index.html          # Main HTML with modal
│   ├── styles.css          # Styling
│   └── modal.js            # Modal logic (eager loading)
├── server/
│   └── server.py           # Flask server
├── tests/
│   └── test_pre_ui.py      # Automated test harness
├── screenshots/            # Generated test screenshots
├── logs/                   # Test and server logs
├── results/                # Test results (JSON)
├── requirements.txt        # Python dependencies
├── setup.sh               # Setup script
├── run_tests.sh           # Test execution script
└── README.md              # This file
```

## Setup

### Prerequisites
- Python 3.8+
- Bash shell (Git Bash on Windows)

### Installation
```bash
# Run setup script
bash setup.sh
```

This will:
1. Create a Python virtual environment
2. Install Flask, Playwright, and dependencies
3. Install Chromium browser for testing

## Running the Application

### Manual Server Start
```bash
# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Start server
python server/server.py
```

Server will run on http://localhost:5000

### Running Tests
```bash
bash run_tests.sh
```

This will:
1. Start the Flask server
2. Run automated Playwright tests
3. Generate screenshots and metrics
4. Save results to `results/results_pre.json`
5. Stop the server

## Test Results

### Output Files
- `results/results_pre.json` - Detailed test metrics and pass/fail status
- `screenshots/` - Screenshots for each test case stage
- `logs/test_output.log` - Complete test execution log
- `logs/server.log` - Server request/response log

### Key Metrics Measured
- **modal_load_ms**: Time from clicking "Create Task" to modal fully loaded
- **time_to_title_visible_ms**: Time until user can see/interact with title field
- **task_create_ms**: Time to complete task creation
- **title_visible_without_scroll**: Whether critical fields visible without scrolling
- **all_loaded_eagerly**: Confirms all data loaded upfront (BAD - should be true)

## Expected Behavior (Pre-Improvement)
- ⚠️ Modal takes 2-8 seconds to open (depending on network/data size)
- ⚠️ Title field not visible without scrolling
- ⚠️ All tags, members, attachments loaded eagerly
- ⚠️ Poor perceived performance on slow networks
- ✓ Basic validation present
- ✓ Form submission works

## Known Issues (By Design)
These are the problems this project demonstrates:
1. **Slow initial load**: Everything loads upfront
2. **Poor field prioritization**: Important fields are low in the form
3. **Network sensitivity**: Performance degrades significantly on slow connections
4. **No progressive enhancement**: User can't start filling form until everything loads

## Technology Stack
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Backend**: Flask (Python)
- **Testing**: Playwright (Python async API)
- **Browser**: Chromium (automated)
