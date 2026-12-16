$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $projectRoot
try {
    $cargoCommand = Get-Command cargo -ErrorAction SilentlyContinue
    $cargoPath = if ($cargoCommand) { $cargoCommand.Source } else { Join-Path $env:USERPROFILE '.cargo/bin/cargo.exe' }
    if (!(Test-Path -LiteralPath $cargoPath)) { throw 'Install Rust >= 1.90 from https://rustup.rs before building' }
    $portableBin = Join-Path $projectRoot '.tools/llvm-mingw/llvm-mingw-20261202-ucrt-x86_64/bin'
    $previousPath = $env:PATH
    $previousTarget = $env:CARGO_TARGET_DIR
    if (Test-Path -LiteralPath $portableBin) { $env:PATH = $portableBin + ';' + $env:PATH }
    # GNU dlltool cannot reliably read Vietnamese paths. Keep build intermediates ASCII.
    $env:CARGO_TARGET_DIR = Join-Path $env:USERPROFILE '.cache/sa-sparrow-target'
    & $cargoPath build --release --locked
    if ($LASTEXITCODE) { throw 'Rust build failed. Windows GNU needs a working llvm-dlltool in PATH (portable LLVM-MinGW supported).' }
    New-Item -ItemType Directory -Force target/release | Out-Null
    Copy-Item -LiteralPath (Join-Path $env:CARGO_TARGET_DIR 'release/sa-sparrow.exe') -Destination target/release/sa-sparrow.exe
} finally {
    $env:PATH = $previousPath
    $env:CARGO_TARGET_DIR = $previousTarget
    Pop-Location
}
