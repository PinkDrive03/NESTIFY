param([string]$Scope='ngchieu',[string]$Project='nestify',[ValidateSet('cloudflare','localhost-run')][string]$Tunnel='localhost-run')
$ErrorActionPreference='Stop'
$nestifyRoot=Split-Path -Parent $PSScriptRoot
& (Join-Path $nestifyRoot '.venv/Scripts/python.exe') (Join-Path $PSScriptRoot 'connect-vercel.py') --scope $Scope --project $Project --tunnel $Tunnel
if ($LASTEXITCODE) {throw 'Vercel connection failed; inspect the reported local log'}
