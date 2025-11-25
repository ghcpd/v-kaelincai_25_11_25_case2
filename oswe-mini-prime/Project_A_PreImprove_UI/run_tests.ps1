param(
  [int]$latency = 0,
  [int]$repeat = 1
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
$venv = Join-Path $root '.venv'

if (-not (Test-Path $venv)) { python -m venv $venv }
# activate
& "$venv\Scripts\Activate.ps1"
python -m pip install -U pip
python -m pip install -r "$root\requirements.txt"
python -m playwright install

Copy-Item ..\test_data.json "$root\data\test_data.json" -Force

$server = Start-Process -NoNewWindow -PassThru -FilePath 'python' -ArgumentList "$root\server\server.py --port 5000 --latency $latency" -RedirectStandardOutput "$root\logs\server_stdout.txt" -RedirectStandardError "$root\logs\server_stderr.txt"
Start-Sleep -Seconds 1

$n=0
while ($n -lt $repeat) {
  pytest -q "$root\tests\test_pre_ui.py"
  $n++
}

Stop-Process -Id $server.Id -Force
Write-Host "Tests finished. Results at $root\results"
