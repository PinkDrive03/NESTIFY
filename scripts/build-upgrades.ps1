param([switch]$RebuildFrozenD0)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$cargo=Join-Path $env:USERPROFILE '.cargo/bin/cargo.exe'
$linker=Join-Path $root '.tools/llvm-mingw/llvm-mingw-20261202-ucrt-x86_64/bin'
if (Test-Path -LiteralPath $linker) {$env:PATH=$linker+';'+$env:PATH}
$revision='6186a79ecc33ba74a4b559b74eb68910c830e073'
foreach ($name in @('sparrow-original','sparrow-augmented')) {
    $path=Join-Path $root ('vendor/'+$name)
    if (!(Test-Path -LiteralPath (Join-Path $path '.git'))) {
        git clone https://github.com/JeroenGar/sparrow.git $path
        if ($LASTEXITCODE -ne 0) {throw 'Sparrow clone failed'}
        git -C $path checkout --detach $revision
        if ($LASTEXITCODE -ne 0) {throw 'Sparrow checkout failed'}
    }
    $head=git -C $path rev-parse HEAD
    if ($head -ne $revision) {throw ('Unexpected upstream revision: '+$path)}
}
$original=Join-Path $root 'vendor/sparrow-original'
$status=git -C $original status --porcelain --untracked-files=no
if ($status) {throw 'Original baseline has tracked changes; refusing to build a contaminated B0'}
$augmented=Join-Path $root 'vendor/sparrow-augmented'
git -C $augmented apply --reverse --check (Join-Path $root 'patches/sparrow-augmentation.patch') 2>$null
if ($LASTEXITCODE -ne 0) {
    git -C $augmented apply --check (Join-Path $root 'patches/sparrow-augmentation.patch')
    if ($LASTEXITCODE -ne 0) {throw 'Augmented checkout is neither pristine nor the expected patched revision'}
    git -C $augmented apply (Join-Path $root 'patches/sparrow-augmentation.patch')
    if ($LASTEXITCODE -ne 0) {throw 'Augmentation patch failed'}
}
# Restore the recorded original workspace lock; never resolve fresh versions for B0.
Copy-Item -LiteralPath (Join-Path $root 'research/upgrades/provenance/B0/Cargo.lock') -Destination (Join-Path $original 'Cargo.lock')
$out=Join-Path $root 'target/release'
New-Item -ItemType Directory -Path $out -Force | Out-Null
foreach ($crate in @('engine-baseline','engine-upgrades')) {
    # ASCII build path is required by the portable GNU linker on this workstation.
    $env:CARGO_TARGET_DIR=Join-Path $env:USERPROFILE ('.cache/sa-sparrow-'+$crate+'-target')
    & $cargo build --release --locked --manifest-path (Join-Path $root ($crate+'/Cargo.toml'))
    if ($LASTEXITCODE -ne 0) {throw ('Build failed: '+$crate)}
    $binary=if ($crate -eq 'engine-baseline') {'sparrow-iu-baseline.exe'} else {'dam-sparrow.exe'}
    # Current source includes the optional snapshot layer. Never overwrite the
    # historical D0 executable with a different source version under its name.
    $destination=if ($crate -eq 'engine-upgrades') {'dam-sparrow-snapshot.exe'} else {$binary}
    Copy-Item -LiteralPath (Join-Path $env:CARGO_TARGET_DIR ('release/'+$binary)) -Destination (Join-Path $out $destination)
}
$frozen=Join-Path $root 'research/upgrades/baselines/D0-v3'
$frozenBinary=Join-Path $frozen 'target/release/dam-sparrow.exe'
$historical=Join-Path $out 'dam-sparrow.exe'
if ($RebuildFrozenD0) {
    # Build a COPY: immutable source and manifest bytes stay unchanged. Only
    # relative dependency locations are relocated in the disposable manifest.
    $copy=Join-Path $root '.tools/d0-reproduction'
    New-Item -ItemType Directory -Path (Join-Path $copy 'src') -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $frozen 'Cargo.lock') -Destination (Join-Path $copy 'Cargo.lock')
    Get-ChildItem -LiteralPath (Join-Path $frozen 'src') -Filter '*.rs' | Copy-Item -Destination (Join-Path $copy 'src')
    $manifest=[IO.File]::ReadAllText((Join-Path $frozen 'Cargo.toml'))
    $vendorPath=($root.Replace('\','/')+'/vendor/')
    $manifest=$manifest.Replace('path = "../vendor/','path = "'+$vendorPath)
    [IO.File]::WriteAllText((Join-Path $copy 'Cargo.toml'),$manifest,[Text.UTF8Encoding]::new($false))
    $env:CARGO_TARGET_DIR=Join-Path $env:USERPROFILE '.cache/sa-sparrow-frozen-d0-target'
    & $cargo build --release --locked --manifest-path (Join-Path $copy 'Cargo.toml')
    if ($LASTEXITCODE -ne 0) {throw 'Frozen D0 rebuild failed'}
    Copy-Item -LiteralPath (Join-Path $env:CARGO_TARGET_DIR 'release/dam-sparrow.exe') -Destination $historical
    Write-Output 'Rebuilt historical D0 source; binary bytes may differ from the recorded compiler build.'
} elseif (!(Test-Path -LiteralPath $historical)) {
    if (!(Test-Path -LiteralPath $frozenBinary)) {throw 'Historical D0 binary missing; use -RebuildFrozenD0 to compile its frozen source.'}
    $expected=(Get-Content -Raw -LiteralPath (Join-Path $frozen 'manifest.json') | ConvertFrom-Json).files.'target\release\dam-sparrow.exe'
    if ((Get-FileHash -LiteralPath $frozenBinary -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {throw 'Frozen D0 binary hash mismatch'}
    Copy-Item -LiteralPath $frozenBinary -Destination $historical
}
$env:CARGO_TARGET_DIR=Join-Path $env:USERPROFILE '.cache/sa-sparrow-original-target'
& $cargo build --release --locked --manifest-path (Join-Path $original 'Cargo.toml') -p sparrow-cli --bin sparrow --features only_final_svg
if ($LASTEXITCODE -ne 0) {throw 'B0 build failed'}
Copy-Item -LiteralPath (Join-Path $env:CARGO_TARGET_DIR 'release/sparrow.exe') -Destination (Join-Path $out 'sparrow-original.exe')
Write-Output 'Built separate B0, B1 and optional-snapshot DAM executables. Stable SA and historical D0 were preserved unless explicitly rebuilding D0.'
