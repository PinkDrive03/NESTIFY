# Regression evidence — completed pilot and release checks

The pre-upgrade source/binary and original source remain available; failed prototypes do not silently replace them. All raw pilot failures are retained rather than replaced with simulated or borrowed results.

## Fixed during calibration

| Failure | Evidence / fix |
|---|---|
| Original-f64 boundary vertices a few microns outside after f32 search | Internal validator rejected candidate and preserved the feasible fallback. Rigid f64 translation correction plus complete pair revalidation added |
| Local separation deadline ended the entire carrier loop | Premature 15-second runs ended around 5–7 seconds without reaching the bound. Global deadline now controls the outer loop; local budgets reset per attempt |
| OneDrive denied checkpoint replacement | Recorded `PermissionError: WinError 5`; checkpoints moved to unique system-temp directories and immutable numbered generations |
| Unicode error diagnostics crashed under cp1252 | Worker/parent use UTF-8 and explicit worker-exit reporting |
| Optional module failure could mask exit status | Parent now exposes nonzero worker exits and preserves the latest checksum-valid generation |
| Root pytest discovered third-party repository tests | Added `pytest.ini` limiting project discovery to `tests/`; upstream test dependencies/data are not confused with this project's checks |

Smoke/calibration directories with `EXCLUDED.json` are not module-acceptance evidence. Main-matrix cold-start failures and deadline violations remain in the measured table and contribute zero effective sets when over budget. Empty output can be geometrically valid while the run still failed operationally; both are reported.

## Residual limitations to assess

- The Windows host is not a real-time system. Interpreter startup and scheduling can exhaust a 5-second budget before a first feasible result. Hard-120-second competition compliance and all shorter-budget observations are reported separately.
- Search clearance 1.02 mm / circumscribed circles can miss exact original-geometry fits. E7 contact candidates alone do not eliminate that limitation. C0 explores only cases where a construction plus an independent mathematical bound settles the objective.
- E4 is local-region annealing, not a reproduction of cross-layout/manual region replacement. E5 demand scores refresh per target; they are not a global motif-allocation solver. E6 removes soft suggestions rather than moving rigid clusters.
- Sample-evaluator throughput is instrumented only in the augmented core; it is not every CDE call. Missing counters remain unavailable.
- Native constructors/iterations can overrun an internal slice; the external process watchdog protects the exported feasible fallback. Post-benchmark process-tree cleanup and CLI failure-status fixes are tested below; they are not credited as measured search improvements.

Final win/tie/loss, worst-case regression and seed variance are derived from actual paired outputs, not from these descriptions.

## Timing measurement correction

The first full development matrix records time from the first Python statement in the CLI. It includes worker/native startup, preprocessing, optimization, validation and export, but does not separately observe top-level interpreter/process launch. It is retained as diagnostic data. Subsequent matrices anchor `DAM_ORIGIN` in the external controller before process launch, record observed command wall time and use an external tree watchdog. A separate strict primary repeat covers all primary variants and all five budgets; the older times are not silently relabeled as startup-inclusive measurements.


## Completed measured studies

The upgrade suite contains **1,192 measured trials**: 1,002 generic IU/stress/ablation/IO/primary runs, 160 certificate prototype/actual-CLI paired runs, and 30 pristine strip runs. These are repeated budgets/seeds on **six distinct official inputs**, ten independent geometry stress inputs and three upstream international strip inputs. Auditing 1,000 files is not the same as solving 1,000 benchmark instances.

All 1,162 published IU-schema/stress JSON files were independently revalidated after export, with counts matching the reports. Empty placements are valid with n=0; they do not establish successful packing. All 160 certificate/control runs were valid and within their measured wall budgets. Of 30 B0 strip runs, 17 have final JSON passing the separate strip diagnostic; 13 have no final export and remain unavailable rather than fabricated scores.

The earlier diagnostic development-v3 matrix retains **four over-budget observations and seven worker/cold-start errors**. These are not hidden by its geometrically valid empty fallbacks. The startup-inclusive strict primary repeat has **130/130 valid outputs, no over-budget run and no worker error** across all 13 variants, all five budgets and two seeds on one official development input. Other completed generic matrices have zero measured invalid outputs, deadline violations or worker errors. Raw per-run artifacts, clock origins and failures remain in the evidence index.

## Quality regressions and interpretation

- In diagnostic validation, E8-trial has mean +0.60 complete sets but worst loss −2 over 20 paired cases/budgets/seeds. It fails the severe-regression gate despite a positive average.
- IO0/IO1 have development mean changes −0.05/0.00. Both lose three sets on thin-offset at 15 seconds for both seeds (40 versus B2's 43 in that IO study), despite positive average stress changes. No candidate was selected before held-out confirmation.
- The strict primary repeat gives E8-trial −0.5 mean sets at 5 seconds, ties at 15/30/60, and +0.5 at 120, each budget only two paired observations. At 120, E4 averages 25 sets versus B2's 24, but this isolated result does not establish safety across budgets/groups. Defaults are not selected from these late results.
- Native sample counts and the 13% warm-construction microbenchmark reduction are not complete-set gains. D0 changes initialization/slice behavior relative to B2; preserving more native work can reduce target-insertion opportunities in a short budget. Thin-offset losses appear in the carrier as well as IO variants, with zero final-candidate rejections. Initialization/target-search granularity is a plausible explanation, not a proven causal attribution without deeper profiling.

The old first-statement-clock matrices remain diagnostic. New clocks start before process launch. Fixed method order, concurrent P-core trials, filesystem caches, thermal behavior and shared-host scheduling can affect outcomes; two seeds and six inputs do not establish statistical significance or universal non-regression. Descriptive strata and coverage are exported in groups.csv / group-coverage.json; unmeasured groups remain unmeasured.

## Post-benchmark operational corrections

Before changing runtime code, `baselines/python-study-v1` captured the shared Python / strict-study source. COVERAGE.json compares recorded hashes against each historical manifest; the older validation harness version differs, and excluded calibration variants are not claimed to be exact current-source matches. Frozen B2 and D0-v3 source/binary hashes remain unchanged.

The release adds descendant-aware termination for native adapters (including Windows venv launchers), unique staging files with bounded PermissionError retry, input/output alias protection and seed checks in the research CLI, nonzero exit status on operational engine/worker errors, and preservation of the outer clock across ablation bootstrap. These are operational fixes, not retrospective changes to benchmark data or credited search-quality gains. Historical comparisons still refer to their recorded source/binary versions; rerun in a new directory for comparative claims about release timings.

46 project Python tests pass, including a real spawned process-family cleanup test, injected transient/persistent file locks, corrupted/mirrored/incomplete geometry, input overwrite prevention, worker-error fallback/status and native CLI/API paths. Four release Rust tests pass, including all-off sample/evaluation/RNG equality and native snapshot pose/remaining-demand preservation. A Starlette/httpx deprecation warning remains; tests have no failure or skip.

Actual release API checks: a certified circle job/export returns three valid sets, SSE carries real events, and a native Stop request retains eight valid sets observed before cancellation. Frontend source is unchanged from the original working Studio; its earlier TypeScript/Vite build and browser checks remain applicable. The server was restarted on localhost with release code.

The final default offline CLI command (one pinned P core) returned 25 valid sets, 76.3074% utilization, WA 2.132332 m², exit 0 and observed whole-command wall time 113.818 seconds under the 120-second limit. This is a smoke test, not a paired quality improvement claim. Python network audit hooks were active; they are not an OS firewall. The public BTC web worker + rigidity adapter also accepted n=25, but neither it nor internal f64 validation is official submission-checker certification.


## Residual boundaries

C0 is a classical single-type conditional bound/construction, inapplicable to the audited official multi-type corpus; it does not establish a higher official dataset score. Search still uses f32 and conservative proxies; exported original geometry uses f64 and decimal revalidation. General exact-clearance recovery, full cross-layout region replacement, global motif allocation, a full adaptive bandit and native SAT-LUT acceleration are not implemented or claimed. Windows offline CLI/web are exercised; other platforms and dedicated contest hardware remain untested. This is a private research prototype, not a contest-ready submission or a proven state-of-the-art solver.

Post-fix research-CLI smoke runs on examples/mixed.json also complete within five seconds: E8-trial 14 valid sets in 3.673 s, B3 4 valid sets in 3.963 s. This demonstrates working adapters/flags and does not compare their performance on official inputs.
