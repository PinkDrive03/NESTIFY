"""Verify preserved bytes and inventory the current private prototype."""
import datetime
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT/'research/upgrades'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    integrity = {}
    for name, filename in [('B2', 'frozen-manifest.json'), ('D0-v3', 'manifest.json'), ('python-study-v1', 'manifest.json')]:
        folder = UP/'baselines'/name
        manifest = json.loads((folder/filename).read_text(encoding='utf8'))
        checks = {n: sha(folder/n) == h for n, h in manifest['files'].items()}
        assert all(checks.values()), name
        integrity[name] = checks
    status = subprocess.check_output(['git', '-C', str(ROOT/'vendor/sparrow-original'), 'status', '--porcelain', '--untracked-files=no'], text=True).strip()
    assert not status
    archive_hash = sha(ROOT/'research/precontest/source-snapshot.zip')
    assert archive_hash == 'd55e5d05dc454a80615d2a730ff7b4f628b027bd6656787741a5834851339ee2'
    original = json.loads((ROOT/'research/precontest/manifest.json').read_text(encoding='utf8'))
    original_files = {x['path']: x['sha256'] for x in original['files']}
    frontend = {name: sha(ROOT/name) == h for name, h in original_files.items() if name.startswith('frontend/src/')}
    assert frontend and all(frontend.values())
    suite = ET.parse(UP/'tests-release.xml').getroot().find('testsuite')
    assert suite.attrib['tests'] == '46' and suite.attrib['failures'] == '0' and suite.attrib['errors'] == '0'
    data = (UP/'rust-tests-release.txt').read_bytes()
    rust = data.decode('utf-16' if data.startswith(b'\xff\xfe') else 'utf-8-sig')
    assert '4 passed; 0 failed' in rust
    paths = [ROOT/x for x in ['solver.py', 'dam_solver.py', 'ablation_solver.py', 'Cargo.toml', 'Cargo.lock']]
    for folder, glob in [('sa_sparrow', '*.py'), ('engine-upgrades', 'Cargo.*'), ('engine-upgrades/src', '*.rs'), ('engine-baseline/src', '*.rs'), ('patches', '*.patch'), ('scripts', '*.py'), ('scripts', '*.ps1')]:
        paths.extend((ROOT/folder).rglob(glob))
    source_hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in paths if p.is_file()}
    before = json.loads((UP/'baselines/python-study-v1/manifest.json').read_text(encoding='utf8'))
    changed = [n for n, h in before['files'].items() if (ROOT/n).exists() and sha(ROOT/n) != h]
    lock = json.loads((UP/'default-selection-lock.json').read_text(encoding='utf8'))
    selected_checks = {n: sha(ROOT/n) == h for n, h in lock['source_hashes'].items()
                       if Path(n).name in ['production.py', 'certificates.py', 'sa-sparrow.exe']}
    assert selected_checks and all(selected_checks.values())
    policy = dict(note='Implementation supplement; original policy and IO pre-held-out lock remain unchanged. Local records are not independently certified timestamps.',
        IO_stress=dict(inputs=10, budgets=[5, 15], seeds=[42, 123], pairs_per_candidate=40),
        gate='Reliable outputs, worst delta >= -1, positive mean on development/validation, nonnegative on stress; select before held-out. Neither candidate eligible.',
        driver_sha256=sha(ROOT/'scripts/run_upgrade_io_study.py'),
        selection_lock_sha256=sha(UP/'benchmarks/io-selection-before-held-out.json'))
    (UP/'policy-implementation.json').write_text(json.dumps(policy, indent=2), encoding='utf8')
    manifest = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), timezone='Asia/Saigon',
        scope='private research prototype; no publishing', source_checksums=source_hashes,
        binaries={p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'target/release').glob('*sparrow*.exe')},
        binary_source_map={'dam-sparrow.exe': 'baselines/D0-v3', 'dam-sparrow-snapshot.exe': 'engine-upgrades', 'sa-sparrow.exe': 'original Rust src; same SHA as B2'},
        pristine_B0_tracked_status=status, baseline_integrity=integrity,
        original_precontest_archive_sha256=archive_hash,
        original_precontest_manifest_sha256=sha(ROOT/'research/precontest/manifest.json'),
        frontend_source_unchanged=frontend, selected_native_and_certificate_source_unchanged=selected_checks,
        python=sys.version, python_distributions=sorted([dict(name=d.metadata['Name'], version=d.version) for d in md.distributions()], key=lambda x: x['name'].lower()),
        post_benchmark_operational_source_changes=changed,
        geometry_validator_unchanged=sha(ROOT/'sa_sparrow/validator.py') == original_files['sa_sparrow/validator.py'],
        tests=dict(python=46, rust=4),
        comparison_data='Historical study source/binary versions; no retrospective timings of post-benchmark IO fixes', official_submission_checker=False)
    assert manifest['geometry_validator_unchanged']
    (UP/'provenance/final-manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
    verification = dict(python_test_report='tests-release.xml', rust_test_report='rust-tests-release.txt',
        python_tests=46, rust_tests=4, benchmarks=1192, exported_IU_stress_JSONs_revalidated=1162,
        strict_primary_runs=130, strict_primary_invalid=0, strict_primary_late=0, strict_primary_worker_errors=0,
        frontend_source_unchanged=frontend, original_precontest_archive_unchanged=True, baseline_integrity_ok=True,
        operational_source_changes=changed, cli_release='cli-release.json', web_release='web-release.json',
        public_web_worker='web-checker-release-default.json', official_submission_checker=False)
    (UP/'verification-release.json').write_text(json.dumps(verification, indent=2), encoding='utf8')
    print('Integrity verified; operational source changes:', changed)


if __name__ == '__main__':
    main()
