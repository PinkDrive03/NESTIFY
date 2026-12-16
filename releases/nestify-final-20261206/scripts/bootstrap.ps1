param([switch]$SkipPython, [switch]$SkipFrontend)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
$repositories = @(
    @('ITHackathon','https://github.com/miqua2308/ITHackathon.git','74dc598ba24ae50e4b483cc6d452a932927db66c'),
    @('sparrow','https://github.com/JeroenGar/sparrow.git','6186a79ecc33ba74a4b559b74eb68910c830e073'),
    @('jagua-rs','https://github.com/JeroenGar/jagua-rs.git','c698d366f470ff22c0f90dc1ff6382ec901d5c2c'),
    @('packingsolver','https://github.com/fontanf/packingsolver.git','89be6988c37f97c2e0c7b2dbb79266fd9149d0ff')
)
foreach ($repo in $repositories) {
    $destination = Join-Path $projectRoot ('vendor/' + $repo[0])
    if (!(Test-Path -LiteralPath $destination)) {
        & git clone $repo[1] $destination
        if ($LASTEXITCODE) { throw "Clone failed: $($repo[0])" }
        & git -C $destination checkout --detach $repo[2]
        if ($LASTEXITCODE) { throw "Checkout failed: $($repo[0])" }
    } else {
        $revision = & git -C $destination rev-parse HEAD
        if ($revision -ne $repo[2]) { throw "Unexpected revision in $destination; preserve and inspect it before proceeding" }
    }
}
& git -C vendor/sparrow apply --reverse --check (Join-Path $projectRoot 'patches/sparrow-deadline.patch') 2>$null
if ($LASTEXITCODE) {
    & git -C vendor/sparrow apply (Join-Path $projectRoot 'patches/sparrow-deadline.patch')
    if ($LASTEXITCODE) { throw 'Unable to apply documented Sparrow deadline patch' }
}
if (!$SkipPython) {
    if (!(Test-Path -LiteralPath '.venv/Scripts/python.exe')) { & python -m venv .venv }
    & .venv/Scripts/python.exe -m pip install -r requirements.txt
    if ($LASTEXITCODE) { throw 'Python dependency installation failed' }
}
& "$PSScriptRoot/build-engine.ps1"
if (!$SkipFrontend) {
    $pnpmCommand = Get-Command pnpm -ErrorAction SilentlyContinue
    $pnpmPath = if ($pnpmCommand) { $pnpmCommand.Source } else { Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/fallback/pnpm.cmd' }
    if (!(Test-Path -LiteralPath $pnpmPath)) { throw 'Install pnpm before building the frontend' }
    Push-Location frontend
    try {
        & $pnpmPath install --frozen-lockfile
        if ($LASTEXITCODE) { throw 'Frontend dependency installation failed' }
        & $pnpmPath run build
        if ($LASTEXITCODE) { throw 'Frontend build failed' }
    } finally { Pop-Location }
}
Write-Output 'Ready. Start with: .venv/Scripts/python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8765'
