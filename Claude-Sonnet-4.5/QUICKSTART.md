# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites Check

Before you begin, ensure you have:

- [ ] Python 3.8 or higher installed
- [ ] pip (Python package manager)
- [ ] Bash shell (Git Bash on Windows, native on Mac/Linux)
- [ ] curl (for health checks)
- [ ] ~500MB free disk space
- [ ] Internet connection (for initial setup)

## Option 1: One-Command Execution (Recommended)

This is the fastest way to run the complete evaluation:

```bash
# Navigate to workspace
cd c:\workSpace

# Run complete evaluation
bash run_all.sh
```

**Time:** ~5-10 minutes (includes setup + testing + report generation)

**Output:** You'll get:
- ✅ Pre-improvement test results
- ✅ Post-improvement test results
- ✅ Comparison report (`compare_report.md`)
- ✅ Screenshots from all tests
- ✅ Detailed logs

## Option 2: Step-by-Step Execution

If you want more control, run each phase separately:

### Step 1: Verify Environment

```bash
bash verify_setup.sh
```

This checks that you have all prerequisites.

### Step 2: Run Pre-Improvement Tests

```bash
cd Project_A_PreImprove_UI
bash setup.sh          # First time only
bash run_tests.sh      # Run tests
```

### Step 3: Run Post-Improvement Tests

```bash
cd ../Project_B_PostImprove_UI
bash setup.sh          # First time only
bash run_tests.sh      # Run tests
```

### Step 4: Generate Report

```bash
cd ..
python generate_report.py
```

### Step 5: View Results

```bash
cat compare_report.md
```

## Option 3: Manual Interactive Testing

Want to see the UI yourself? Start the servers manually:

### Terminal 1: Pre-Improvement

```bash
cd Project_A_PreImprove_UI
source venv/bin/activate    # Windows: venv\Scripts\activate
python server/server.py
```

Open browser: http://localhost:5000

### Terminal 2: Post-Improvement

```bash
cd Project_B_PostImprove_UI
source venv/bin/activate    # Windows: venv\Scripts\activate
python server/server.py
```

Open browser: http://localhost:5001

Now click "Create New Task" in each and compare!

## Windows Users

If you're on Windows, you have two options:

### Option A: Use Git Bash (Recommended)

Git Bash comes with Git for Windows and supports bash scripts:

```bash
# In Git Bash
cd /c/workSpace
bash run_all.sh
```

### Option B: Use PowerShell

We've provided a PowerShell version:

```powershell
# In PowerShell
cd c:\workSpace
.\run_all.ps1
```

## What to Expect

### During Setup (First Time Only)

```
Setting up Pre-Improvement project...
- Creating virtual environment
- Installing Flask, Playwright, dependencies
- Installing Chromium browser
Setup complete!
```

**Time:** 2-3 minutes per project

### During Tests

```
Running tests...
============================================================
Running TC001_Normal: Normal Task Creation
============================================================
✓ Test completed: PASS
  Modal load: 1847.23ms
```

**Time:** 1-2 minutes per project (6 test cases each)

### Final Output

```
Results available at:
  - results/results_pre.json
  - results/results_post.json
  - compare_report.md

Screenshots:
  - Project_A_PreImprove_UI/screenshots/
  - Project_B_PostImprove_UI/screenshots/
```

## Viewing Results

### Quick View

```bash
# See summary
head -50 compare_report.md

# See all results
cat compare_report.md
```

### Detailed Analysis

```bash
# View raw JSON
cat results/aggregated_metrics.json | python -m json.tool

# View screenshots
ls Project_A_PreImprove_UI/screenshots/
ls Project_B_PostImprove_UI/screenshots/
```

### Open in Browser

```bash
# Convert markdown to HTML (if you have markdown viewer)
# Or just open in VS Code, GitHub, etc.
code compare_report.md
```

## Common First-Time Issues

### Issue: "python: command not found"

**Solution:** Ensure Python is in your PATH. Try `python3` instead of `python`.

### Issue: "bash: command not found"

**Solution:** On Windows, use Git Bash or PowerShell version (`run_all.ps1`).

### Issue: "Permission denied" when running scripts

**Solution:** Make scripts executable:
```bash
chmod +x run_all.sh verify_setup.sh
```

### Issue: Tests fail with network errors

**Solution:** Check firewall/antivirus. Playwright needs to download Chromium on first run.

## Quick Validation

After running, verify everything worked:

```bash
# Check results exist
ls results/results_pre.json results/results_post.json

# Check report exists
ls compare_report.md

# Check screenshots exist (should have ~50 total)
ls Project_A_PreImprove_UI/screenshots/ | wc -l
ls Project_B_PostImprove_UI/screenshots/ | wc -l
```

All files present? ✅ You're done!

## Next Steps

1. **Read the comparison report:**
   ```bash
   cat compare_report.md
   ```

2. **Explore the code:**
   - Pre-improvement: `Project_A_PreImprove_UI/src/`
   - Post-improvement: `Project_B_PostImprove_UI/src/`

3. **Examine screenshots:**
   - Before/after visual comparison
   - Each wizard step captured

4. **Review test data:**
   ```bash
   cat test_data.json
   ```

5. **Check test logs:**
   ```bash
   cat Project_A_PreImprove_UI/logs/test_output.log
   cat Project_B_PostImprove_UI/logs/test_output.log
   ```

## Get Help

If you encounter issues:

1. Check `EXAMPLE_OUTPUT.md` to see what expected output looks like
2. Review project-specific READMEs:
   - `Project_A_PreImprove_UI/README.md`
   - `Project_B_PostImprove_UI/README.md`
3. Check the main `README.md` troubleshooting section
4. Review test logs in `logs/` directories

## Summary of Commands

| What | Command |
|------|---------|
| Run everything | `bash run_all.sh` |
| Verify setup | `bash verify_setup.sh` |
| Pre-improvement only | `cd Project_A_PreImprove_UI && bash run_tests.sh` |
| Post-improvement only | `cd Project_B_PostImprove_UI && bash run_tests.sh` |
| View report | `cat compare_report.md` |
| Start pre-improvement server | `cd Project_A_PreImprove_UI && python server/server.py` |
| Start post-improvement server | `cd Project_B_PostImprove_UI && python server/server.py` |

---

**Ready?** Run `bash run_all.sh` and wait 5-10 minutes. That's it!
