@echo off
REM Master script to run both projects and generate comparison report
REM Windows batch version

setlocal enabledelayedexpansion

echo.
echo ================================================================
echo          UI/UX IMPROVEMENT EVALUATION FRAMEWORK
echo ================================================================
echo.

REM Get workspace root
set WORKSPACE_ROOT=%~dp0

echo [MAIN] Workspace Root: %WORKSPACE_ROOT%
echo [MAIN] Starting complete evaluation...
echo.

REM Create results directory
if not exist "%WORKSPACE_ROOT%results" mkdir "%WORKSPACE_ROOT%results"

REM Log file
set LOG_FILE=%WORKSPACE_ROOT%results\run_all.log
echo [%date% %time%] === UI/UX EVALUATION START === >> "%LOG_FILE%"

REM Run Project A
echo.
echo ================================================================
echo Running Project A (Pre-Improvement)
echo ================================================================
echo.
cd /d "%WORKSPACE_ROOT%Project_A_PreImprove_UI"
call run_tests.sh
set PROJECT_A_STATUS=%ERRORLEVEL%
echo [%date% %time%] Project A Status: %PROJECT_A_STATUS% >> "%LOG_FILE%"

REM Run Project B
echo.
echo ================================================================
echo Running Project B (Post-Improvement)
echo ================================================================
echo.
cd /d "%WORKSPACE_ROOT%Project_B_PostImprove_UI"
call run_tests.sh
set PROJECT_B_STATUS=%ERRORLEVEL%
echo [%date% %time%] Project B Status: %PROJECT_B_STATUS% >> "%LOG_FILE%"

REM Generate comparison report
echo.
echo ================================================================
echo Generating Comparison Report
echo ================================================================
echo.
cd /d "%WORKSPACE_ROOT%"

REM Use Python to generate the report
python -c "
import json
from pathlib import Path
from datetime import datetime

workspace_root = Path(r'%WORKSPACE_ROOT%')
project_a = workspace_root / 'Project_A_PreImprove_UI'
project_b = workspace_root / 'Project_B_PostImprove_UI'

# Load results
try:
    with open(project_a / 'results' / 'results_pre.json') as f:
        pre = json.load(f)
except:
    pre = None

try:
    with open(project_b / 'results' / 'results_post.json') as f:
        post = json.load(f)
except:
    post = None

# Generate report
report = []
report.append('# UI/UX Improvement Evaluation Report\n')
report.append(f'**Generated**: {datetime.now().strftime(\"%%Y-%%m-%%d %%H:%%M:%%S\")}\n\n')

report.append('## Executive Summary\n\n')
report.append('This report compares two implementations of a task creation modal:\n')
report.append('- **Project A (Pre-Improvement)**: Modal with eager loading (broken UX)\n')
report.append('- **Project B (Post-Improvement)**: Multi-step wizard with lazy loading\n\n')

if pre and post and 'aggregate_metrics' in pre and 'aggregate_metrics' in post:
    pre_modal = pre['aggregate_metrics'].get('avg_modal_open_time_ms', 0)
    post_modal = post['aggregate_metrics'].get('avg_modal_open_time_ms', 0)
    
    improvement = ((pre_modal - post_modal) / pre_modal * 100) if pre_modal > 0 else 0
    
    report.append('## Key Metrics\n\n')
    report.append(f'| Metric | Pre-Improvement | Post-Improvement | Improvement |\n')
    report.append(f'|--------|-----------------|------------------|-------------|\n')
    report.append(f'| Modal Open Time | {pre_modal:.0f}ms | {post_modal:.0f}ms | {improvement:.1f}% faster ✓ |\n\n')

report.append('## Next Steps\n\n')
report.append('1. Review full report in VS Code or text editor\n')
report.append('2. Check screenshots in Project_A/screenshots and Project_B/screenshots\n')
report.append('3. Review test logs for detailed execution info\n')
report.append('4. Use results for A/B testing decision\n\n')

report.append(f'*See README.md for complete documentation*\n')

with open(workspace_root / 'compare_report.md', 'w') as f:
    f.write(''.join(report))

print('[REPORT] Comparison report generated')
"

REM Summary
echo.
echo ================================================================
echo EVALUATION COMPLETE
echo ================================================================
echo.
echo Project A Status: 
if %PROJECT_A_STATUS% EQU 0 (
    echo [SUCCESS]
) else (
    echo [FAILED]
)
echo.
echo Project B Status:
if %PROJECT_B_STATUS% EQU 0 (
    echo [SUCCESS]
) else (
    echo [FAILED]
)
echo.
echo Results Location: %WORKSPACE_ROOT%results\
echo Report: %WORKSPACE_ROOT%compare_report.md
echo.
echo Next Steps:
echo - Open compare_report.md in VS Code
echo - Review screenshots in Project_*/screenshots/
echo - Check logs in Project_*/logs/
echo.
echo ================================================================
echo.

REM Exit with overall status
if %PROJECT_A_STATUS% EQU 0 if %PROJECT_B_STATUS% EQU 0 (
    exit /b 0
) else (
    exit /b 1
)
