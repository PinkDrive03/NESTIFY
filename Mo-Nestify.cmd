@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0releases\nestify-final-20261206\scripts\connect-vercel.ps1"
if errorlevel 1 (
  echo Nestify connection failed. Please keep this output for troubleshooting.
  pause
  exit /b 1
)
start "" "https://nestify-murex.vercel.app/#studio"
