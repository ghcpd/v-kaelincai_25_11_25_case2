Write-Host "Creating venv and installing dependencies for Project A"
$root = Split-Path $MyInvocation.MyCommand.Path -Parent
python -m venv "$root\.venv"
& "$root\.venv\Scripts\pip.exe" install -r "$root\requirements.txt"
Write-Host "Setup complete. Run tests with: .\run_tests.ps1 or ./run_tests.sh"
