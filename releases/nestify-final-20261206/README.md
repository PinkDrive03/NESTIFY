# Nestify Industrial Decision Support — 2026.12.07-industrial.1

Windows x64 release. Python3.13, pinned requirements.lock.txt; Rust1.100.1 and Cargo.lock for rebuild. Frontend and assets are bundled, with updated workspace typography and navigation. No AI API or network dependency while solving.

## Run

```powershell
# In this release directory; the current machine already has dependencies.
.venv/Scripts/python.exe solver.py input.json output.json
./scripts/start-release.ps1
# Open http://127.0.0.1:8766/
```

Both CLI and Web use sa_sparrow.production → runner and release.json. Default can only be promoted after the recorded acceptance gate. E4/E7/C0 and research portfolios stay off. Candidate source is retained even if rejected. The validator/clearance/geometry precision are unchanged.

## Install / deploy on a Windows VM

Extract nestify-industrial-20261207.zip to a writable directory, install Python3.13 x64, then run scripts/install-release.ps1. This installs exact pinned dependencies; installation can require network. After installation CLI/Web run offline. For offline installation, populate wheels using `python -m pip download -r requirements.lock.txt -d wheels` on a compatible connected Windows x64 machine, then `./scripts/install-release.ps1 -Offline`.

Run `./scripts/start-release.ps1 -Port 8766`. The single-job backend stores uploads and runs on this PC. CLI/Web solving needs no Internet; the public website connection does.

## Vercel frontend + local backend

Production URL: https://nestify-murex.vercel.app (project ngchieu/nestify). Only deploy/vercel is uploaded: static frontend and a server-only API relay. Database/files, solver, validation and CPU work remain local. FarmChain is unchanged. Real public upload → solve → streamed progress → byte-identical JSON export and Stop were verified; see release-evidence/public-integration.json.

After restarting the PC, run:

```powershell
./scripts/connect-vercel.ps1
```

This verifies the package, starts local backend/gateway if needed, creates/reuses an HTTPS tunnel, updates two server-only Vercel environment variables and redeploys the frontend. Requires Node/pnpm or Vercel CLI and an authenticated Vercel account (`vercel login`). Services start hidden; logs/PIDs are in .runtime. Do not terminate unrelated FarmChain processes. Secrets remain in .runtime and Vercel server environment, excluded from the package and browser bundle. Public API access is intentional; there is no login or multi-tenant isolation. Do not upload confidential production data to this public demo.

Keep the PC awake and Internet/backend/gateway/tunnel running. Cloudflare Quick Tunnel has a changing hostname and no uptime guarantee; this is a working public connection, not an always-on hosting SLA. A stable named tunnel requires a Cloudflare account/domain to configure separately. Vercel request limits can restrict uploads to about4.5MB; local uploads allow8MB. Quick Tunnel does not carry SSE, so the Vercel relay streams actual backend events fetched by polling. The frontend reconnects using actual job state; proxy overhead is outside the solver's120s CPU pipeline.

## Rebuild / rollback

`./scripts/build-final.ps1` rebuilds Rust and the unchanged frontend using lockfiles. Frozen B2 binary is shipped separately in engines/; its source backup and the full preceding prototype source archive are in backups/. `./scripts/rollback.ps1` restores B2 as default. Restart the web service after switching. The original project, pristine Sparrow and historical benchmarks remain untouched outside this release.

## Evidence and limits

release-evidence/plan.json declares twelve inputs, strata, common seed, matched CPU affinity and120s budgets. candidate-lock.json predates held-out evaluation. gate.json and SUMMARY.md contain the final decision and measured results, including regressions. Full command wall time includes process launch/exit and JSON output; post-hoc checker time is separate. Internal original-f64 validator and the public BTC worker are not an official submission-checker certificate. Benchmarks are finite and do not establish universal superiority. Source prepared before the contest must still be declared according to BTC rules; this private package is not proof of submission eligibility.


UI update2026-12-07: simpler landing copy; charcoal sidebar; local Be Vietnam Pro; output metrics above the fabric; repeatable four-step guidance with Skip. Dashboard content and all backend/solver/validation/binary hashes are unchanged. The earlier final.1 archive remains available for rollback; existing acceptance results apply to the unchanged engine, not a new benchmark.


Visualization update2026-12-07: piece/set colors and legends; set highlighting; mouse/keyboard/touch piece inspection; per-set component counts; SVG complement mask for remaining fabric, including clearance gaps. All inspection reads actual input/placement JSON; circle area is analytic, polygon angle is inferred only from matching ordered vertices. Engine/validation/output bytes are unchanged. Tests: node --test frontend/tests/layout-data.test.mjs.


## Industrial Decision Support

Analysis: deterministic shape areas, convexity/concavity, original-axis aspect ratios, vertex complexity, weighted distribution and area-only upper bound. Explanations and convergence read original validated best-event timestamps; missing timing is not fabricated. Compare two saved layouts using the existing geometry renderer.

Production: scenarios run unchanged B2 through the existing supervised worker, persist input/output/assumptions locally, and support stop/recovery. Competition locks6000×1500mm/1mm; Industrial supports integer dimensions1–20000mm in the app, with only1mm clearance. Other clearances return422. No geometry scaling/inflation or engine/module changes. Scenario clones never mutate source files or competition configuration. Business assumptions can be edited without another solve.

Planning distinguishes exact demand with partial last sheet from full-load overproduction, uses whole-sheet purchasing, reports stock shortages and material/cost estimates. The partial-sheet preview removes complete sets from an existing validated layout without repacking. Baseline is explicitly user-entered or an actual compatible benchmark; no baseline is preselected. Signed savings are retained, and monthly/quarter/year figures assume repeated identical orders. Inventory is not physically interchangeable across different sheet dimensions. Prices/stock drafts stay in local browser storage; saved scenario assumptions stay on this PC.

Production local URL: http://127.0.0.1:8766/#studio . The old8765 address redirects to the same backend so there is only one job queue. Original prototype source/CLI remains preserved. No external AI service is called. Privacy and formulas are disclosed in the interface.

Tests: node --test frontend/tests/layout-data.test.mjs frontend/tests/decision-data.test.mjs; .venv/Scripts/python.exe -m pytest tests/test_decision.py tests/test_api.py . Evidence: release-evidence/industrial-*.json and industrial-*.xml. Rollback source/frontend snapshot: ../nestify-before-industrial-20261207.zip; extract over this release, restart backend and redeploy the previous frontend. Older full releases remain intact.


2026-12-16 connectivity recovery: local services restored; startup waits for gateway readiness. Cloudflare Quick Tunnel DNS failed; optional localhost.run SSH tunnel uses a pinned published ED25519 host key, no user SSH keys, and the existing authenticated gateway. Free tunnel latency/throttling prevents an uptime guarantee.600 official development sample inputs/summaries are bundled under /samples for read-only viewing when API fails; private uploads and held-out inputs are excluded. Public solver remains dependent on a working tunnel. Reliable on this PC: http://127.0.0.1:8766/#studio . Double-click ../../Mo-Nestify.cmd to reconnect after reboot. Previous packaged releases remain unchanged; live release integrity manifest updated.
