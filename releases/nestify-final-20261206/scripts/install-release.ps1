param([switch]$Offline)
$ErrorActionPreference='Stop'
$nestifyReleaseRoot=Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $nestifyReleaseRoot
if (!(Test-Path -LiteralPath '.venv/Scripts/python.exe')) { & python -m venv .venv; if ($LASTEXITCODE) {throw 'Python 3.13 is required'} }
if ($Offline) { & .venv/Scripts/python.exe -m pip install --no-index --find-links wheels -r requirements.lock.txt }
else { & .venv/Scripts/python.exe -m pip install -r requirements.lock.txt }
if ($LASTEXITCODE) {throw 'Dependency installation failed'}
& .venv/Scripts/python.exe scripts/verify-release.py
if ($LASTEXITCODE) {throw 'Release integrity verification failed'}
