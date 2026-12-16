$ErrorActionPreference='Stop'
$nestifyReleaseRoot=Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $nestifyReleaseRoot
& .venv/Scripts/python.exe scripts/select-engine.py B2
if ($LASTEXITCODE) {throw 'Rollback failed'}
Write-Output 'Default restored to frozen B2. Restart the web service to apply configuration predictably.'
