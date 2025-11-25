Write-Host "Running Project B tests (post-change)"
$root = Split-Path $MyInvocation.MyCommand.Path -Parent
if (-Not (Test-Path "$root\.venv")) {
    Write-Host "Virtualenv not found. Running setup.ps1"
    & pwsh -Command "& '$root\setup.ps1'"
}
& "$root\.venv\Scripts\pytest.exe" -q
