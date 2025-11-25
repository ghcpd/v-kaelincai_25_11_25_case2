# Quick pytest runner for Windows
# Installs dependencies if needed and runs tests

$ErrorActionPreference = "Stop"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Quick Pytest Test Runner" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check if pytest is installed
$pytestInstalled = python -c "import pytest; print('yes')" 2>$null

if ($pytestInstalled -ne "yes") {
    Write-Host "Installing pytest and pytest-cov..." -ForegroundColor Yellow
    pip install pytest pytest-cov
    Write-Host ""
}

# Run tests for Project A
Write-Host "Testing Project A (Pre-Improvement)..." -ForegroundColor Yellow
Set-Location "Project_A_PreImprove_UI"

python -m pytest tests/test_modal_logic.py -v --tb=short --cov-report=term-missing

if ($LASTEXITCODE -ne 0) {
    Write-Host "`nProject A tests failed!" -ForegroundColor Red
    Set-Location ..
    exit $LASTEXITCODE
}

Write-Host "`n✓ Project A tests passed!`n" -ForegroundColor Green
Set-Location ..

# Run tests for Project B
Write-Host "Testing Project B (Post-Improvement)..." -ForegroundColor Yellow
Set-Location "Project_B_PostImprove_UI"

python -m pytest tests/test_wizard_logic.py -v --tb=short --cov-report=term-missing

if ($LASTEXITCODE -ne 0) {
    Write-Host "`nProject B tests failed!" -ForegroundColor Red
    Set-Location ..
    exit $LASTEXITCODE
}

Write-Host "`n✓ Project B tests passed!`n" -ForegroundColor Green
Set-Location ..

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "All tests passed!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan
