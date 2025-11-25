Write-Host "Running full experiment (Pre -> Post)"
$root = Split-Path $MyInvocation.MyCommand.Path -Parent
New-Item -ItemType Directory -Force -Path (Join-Path $root 'results') | Out-Null

Write-Host "=== Project A (pre-change) ==="
Push-Location (Join-Path $root 'Project_A_PreChange')
& .\setup.ps1
if (-not (Test-Path ./logs)) { New-Item -ItemType Directory -Path ./logs | Out-Null }
& .\run_tests.ps1 2>&1 | Tee-Object -FilePath .\logs\log_pre.txt
Pop-Location

Copy-Item -Path "$root\Project_A_PreChange\results\results_pre.json" -Destination "$root\results\results_pre.json" -Force -ErrorAction SilentlyContinue

Write-Host "=== Project B (post-change) ==="
Push-Location (Join-Path $root 'Project_B_PostChange')
& .\setup.ps1
if (-not (Test-Path ./logs)) { New-Item -ItemType Directory -Path ./logs | Out-Null }
& .\run_tests.ps1 2>&1 | Tee-Object -FilePath .\logs\log_post.txt
Pop-Location

Copy-Item -Path "$root\Project_B_PostChange\results\results_post.json" -Destination "$root\results\results_post.json" -Force -ErrorAction SilentlyContinue

Write-Host "Generating report"
python "$root\scripts\generate_report.py"

Write-Host "DONE. Results in: $root\results"
