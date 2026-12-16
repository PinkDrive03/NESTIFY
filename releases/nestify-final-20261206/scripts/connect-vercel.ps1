param([string]$Scope='ngchieu',[string]$Project='nestify')
$ErrorActionPreference='Stop'
$nestifyRoot=Split-Path -Parent $PSScriptRoot
& (Join-Path $nestifyRoot '.venv/Scripts/python.exe') (Join-Path $PSScriptRoot 'connect-vercel.py') --scope $Scope --project $Project
if ($LASTEXITCODE) {throw 'Vercel connection failed; inspect the reported local log'}
