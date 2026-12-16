param([int]$Port=8766,[string]$Bind='127.0.0.1')
$ErrorActionPreference='Stop'
$nestifyReleaseRoot=Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $nestifyReleaseRoot
$nestifyPython=Join-Path $nestifyReleaseRoot '.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $nestifyPython)) {throw 'Run scripts/install-release.ps1 first'}
& $nestifyPython scripts/verify-release.py
if ($LASTEXITCODE) {throw 'Release integrity verification failed'}
& $nestifyPython -m uvicorn backend.app:app --host $Bind --port $Port
