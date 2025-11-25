# Windows PowerShell version of run_all.sh

Write-Host "###############################################################"
Write-Host "# UI/UX Improvement Evaluation"
Write-Host "# Task Management Platform - Modal to Wizard Transformation"
Write-Host "###############################################################"
Write-Host ""
Write-Host "This script will:"
Write-Host "1. Run Pre-Improvement tests (Project A)"
Write-Host "2. Run Post-Improvement tests (Project B)"
Write-Host "3. Generate comparison report"
Write-Host ""

$ROOT_DIR = $PSScriptRoot

# Create results directory
New-Item -ItemType Directory -Force -Path "$ROOT_DIR\results" | Out-Null

Write-Host "==============================================="
Write-Host "STEP 1: Running Pre-Improvement Tests"
Write-Host "==============================================="
Set-Location "$ROOT_DIR\Project_A_PreImprove_UI"

# Check if venv exists
if (-not (Test-Path "venv")) {
    Write-Host "Setting up Pre-Improvement project..."
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    playwright install chromium
}

# Activate venv and run tests
.\venv\Scripts\Activate.ps1
New-Item -ItemType Directory -Force -Path "screenshots", "logs", "results" | Out-Null

Write-Host "Starting server..."
$preServer = Start-Process -FilePath "python" -ArgumentList "server/server.py" -PassThru -RedirectStandardOutput "logs/server.log" -RedirectStandardError "logs/server_error.log" -NoNewWindow

# Wait for server
Start-Sleep -Seconds 3
Write-Host "Running tests..."
python tests/test_pre_ui.py ..\test_data.json 2>&1 | Tee-Object -FilePath "logs/test_output.log"

Stop-Process -Id $preServer.Id -Force -ErrorAction SilentlyContinue

# Copy results
if (Test-Path "results\results_pre.json") {
    Copy-Item "results\results_pre.json" -Destination "$ROOT_DIR\results\"
    Write-Host "✓ Pre-improvement results copied to root"
}

Write-Host ""
Write-Host "==============================================="
Write-Host "STEP 2: Running Post-Improvement Tests"
Write-Host "==============================================="
Set-Location "$ROOT_DIR\Project_B_PostImprove_UI"

# Check if venv exists
if (-not (Test-Path "venv")) {
    Write-Host "Setting up Post-Improvement project..."
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    playwright install chromium
}

# Activate venv and run tests
.\venv\Scripts\Activate.ps1
New-Item -ItemType Directory -Force -Path "screenshots", "logs", "results" | Out-Null

Write-Host "Starting server..."
$postServer = Start-Process -FilePath "python" -ArgumentList "server/server.py" -PassThru -RedirectStandardOutput "logs/server.log" -RedirectStandardError "logs/server_error.log" -NoNewWindow

# Wait for server
Start-Sleep -Seconds 3
Write-Host "Running tests..."
python tests/test_post_ui.py ..\test_data.json 2>&1 | Tee-Object -FilePath "logs/test_output.log"

Stop-Process -Id $postServer.Id -Force -ErrorAction SilentlyContinue

# Copy results
if (Test-Path "results\results_post.json") {
    Copy-Item "results\results_post.json" -Destination "$ROOT_DIR\results\"
    Write-Host "✓ Post-improvement results copied to root"
}

Write-Host ""
Write-Host "==============================================="
Write-Host "STEP 3: Generating Comparison Report"
Write-Host "==============================================="
Set-Location $ROOT_DIR

python generate_report.py

Write-Host ""
Write-Host "###############################################################"
Write-Host "# EVALUATION COMPLETE"
Write-Host "###############################################################"
Write-Host ""
Write-Host "Results available at:"
Write-Host "  - results\results_pre.json"
Write-Host "  - results\results_post.json"
Write-Host "  - results\aggregated_metrics.json"
Write-Host "  - compare_report.md"
Write-Host ""
Write-Host "Screenshots:"
Write-Host "  - Project_A_PreImprove_UI\screenshots\"
Write-Host "  - Project_B_PostImprove_UI\screenshots\"
Write-Host ""
Write-Host "View the comparison report:"
Write-Host "  Get-Content compare_report.md"
Write-Host ""
