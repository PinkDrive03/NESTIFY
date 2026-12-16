param()
$ErrorActionPreference='Stop'
$nestifyReleaseRoot=Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $nestifyReleaseRoot
$nestifyOldPath=$env:PATH
$nestifyOldTarget=$env:CARGO_TARGET_DIR
try {
 $nestifyLLVM=Join-Path $nestifyReleaseRoot '../../.tools/llvm-mingw/llvm-mingw-20261202-ucrt-x86_64/bin'
 if (Test-Path -LiteralPath $nestifyLLVM) {$env:PATH=(Resolve-Path -LiteralPath $nestifyLLVM).Path+';'+$env:PATH}
 $env:CARGO_TARGET_DIR=Join-Path $env:USERPROFILE '.cache/nestify-final-target'
 $nestifyCargo=Get-Command cargo -ErrorAction SilentlyContinue
 $nestifyCargoPath=if ($nestifyCargo) {$nestifyCargo.Source} else {Join-Path $env:USERPROFILE '.cargo/bin/cargo.exe'}
 & $nestifyCargoPath build --release --locked --bin da-sa-sparrow
 if ($LASTEXITCODE) {throw 'Rust build failed; Windows GNU requires LLVM-MinGW/rust-lld or use a configured MSVC toolchain'}
 Copy-Item -LiteralPath (Join-Path $env:CARGO_TARGET_DIR 'release/da-sa-sparrow.exe') -Destination target/release/da-sa-sparrow.exe
 $nestifyPnpm=Get-Command pnpm -ErrorAction Stop
 & $nestifyPnpm.Source --dir frontend install --frozen-lockfile
 if ($LASTEXITCODE) {throw 'Pinned frontend dependencies failed'}
 & $nestifyPnpm.Source --dir frontend run build
 if ($LASTEXITCODE) {throw 'Frontend build failed'}
 Write-Output 'Build complete. An altered candidate must pass a new, explicitly authorized release gate before promotion.'
} finally {$env:PATH=$nestifyOldPath;$env:CARGO_TARGET_DIR=$nestifyOldTarget;Pop-Location}
