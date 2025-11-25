# Run pytest tests for both projects
# PowerShell script

$ErrorActionPreference = "Stop"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Running Pytest Tests: Both Projects" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Test Pre-Improvement Project
Write-Host "Testing Project A (Pre-Improvement)..." -ForegroundColor Yellow
Set-Location "Project_A_PreImprove_UI"

if (-not (Test-Path "venv")) {
    Write-Host "Virtual environment not found. Run setup.sh first." -ForegroundColor Red
    exit 1
}

& "venv\Scripts\Activate.ps1"

pytest tests/test_modal_logic.py -v --tb=short --cov=. --cov-report=term-missing --cov-report=html:htmlcov

if ($LASTEXITCODE -ne 0) {
    Write-Host "Pre-improvement tests failed!" -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host ""
Write-Host "✓ Pre-improvement tests passed!" -ForegroundColor Green
Write-Host ""

deactivate
Set-Location ..

# Test Post-Improvement Project
Write-Host "Testing Project B (Post-Improvement)..." -ForegroundColor Yellow
Set-Location "Project_B_PostImprove_UI"

if (-not (Test-Path "venv")) {
    Write-Host "Virtual environment not found. Run setup.sh first." -ForegroundColor Red
    exit 1
}

& "venv\Scripts\Activate.ps1"

pytest tests/test_wizard_logic.py -v --tb=short --cov=. --cov-report=html:htmlcov

if ($LASTEXITCODE -ne 0) {
    Write-Host "Post-improvement tests failed!" -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host ""
Write-Host "✓ Post-improvement tests passed!" -ForegroundColor Green
Write-Host ""

deactivate
Set-Location ..

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "All pytest tests passed!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Coverage reports:" -ForegroundColor Cyan
Write-Host "  Pre-improvement:  Project_A_PreImprove_UI/htmlcov/index.html"
Write-Host "  Post-improvement: Project_B_PostImprove_UI/htmlcov/index.html"
Write-Host ""
