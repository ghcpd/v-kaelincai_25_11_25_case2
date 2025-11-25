Write-Host "Project B setup: create venv and install requirements"
$root = Split-Path $MyInvocation.MyCommand.Path -Parent
python -m venv "$root\.venv"
& "$root\.venv\Scripts\pip.exe" install -r "$root\requirements.txt"
