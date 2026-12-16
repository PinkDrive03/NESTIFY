# Module acceptance — selected conditional gate, search portfolios remain opt-in

The stable CLI and Studio retain the existing B2 search implementation. Only the conditional C0 boundary certificate is enabled through `sa_sparrow/production.py`. No E1–E8 or IO search portfolio replaces B2. Implementations, native baselines and failed experiments are retained for reproducibility.

Decisions follow `research/upgrades/acceptance-policy.json`: prioritize complete sets and corresponding waste; require valid serialized output, compliant wall time, no unhandled failure, positive mean quality changes on development/validation and worst paired loss no worse than one set. A loss of two or more sets is a severe regression. Passing a finite pilot is not universal non-regression or state-of-the-art evidence.

| Component | Disposition | Measured evidence / reason |
|---|---|---|
| Pristine B0 / minimal B1 | Retained as independent controls | Pinned upstream source, separate lockfiles/binaries. B0 strip objective is reported separately from IU sets |
| Frozen B2 | Retained as native default | Pre-upgrade source/binary bytes remain intact; new wrapper delegates to the existing runner when C0 is inapplicable |
| D0 carrier | Explicit research control | Full native exploration/compression/default GLS can spend more time per target than B2. Do not attribute carrier differences to a motif or cache |
| E1 / E5 / E6 | Opt-in prototypes; not accepted as defaults | Pair motifs, heuristic demand scores and suggestion expiry have individual/leave-one-out runs. Some development gains do not establish validation-wide robustness |
| E2 / B2-cache | Opt-in validation acceleration | Differential tests and profiling show reusable original-geometry work. B2-cache still loses quality on development at 120 s despite gains on another validation input; faster validation alone is insufficient |
| E3 | Opt-in bounded QMC proposals | Preserves native continuous sampling; no evidence of broad quality dominance |
| E4 | Opt-in local-region annealing | A narrower automatic operator than the cited manual/cross-layout pipeline; carrier/portfolio regressions prevent default adoption |
| E7 | Opt-in contact proposals | Cannot overcome all conservative 1.02 mm search-gap/circle-surrogate exact-fit limitations |
| E8-trial | Not accepted as full default | Diagnostic validation: 20 paired runs, mean +0.60 sets but worst −2. The severe-loss gate fails even though the average is positive |
| IO0 | Not eligible before held-out | Development mean −0.05 / worst −1; validation +0.40 / worst 0; stress +0.55 / worst −3 |
| IO1 | Not eligible before held-out | Development mean 0.00 / worst −1; validation +0.60 / worst 0; stress +0.55 / worst −3 |
| C0 | Conditionally accepted, independently switchable | Construction must attain a rational/interval upper bound and pass original-geometry validation after serialization; 80 prototype/control + 80 actual CLI/control runs, all valid and within all five budgets |

IO development has 20 pairs per candidate, validation 10, stress 40. Both candidates are reliable on those measured outputs but fail the quality gate. `io-selection-before-held-out.json` records **selected=null before the IO held-out runs**. Their held-out results cannot select an alternative. The later `default-selection-lock.json` records the final native/C0 decision before the strict primary repeat finished; it does not pretend to be an earlier timestamp than it is.

## C0 scope and actual integration

Four independently generated exact-fit cases were tested at 5/15/30/60/120 seconds with seeds 42/123. Each method has 40 runs per study. The immutable B2 control and the actual CLI's disabled-certificate route return zero sets in these cases. C0 returns respectively 1 rectangle, 1 circle, 2 rectangles at exactly 1 mm separation, and 3 radius-750 mm circles on a 6000 × 1500 mm sheet. The small-container cases are geometry subsystem tests, not official IU instances. Every published decimal JSON was checked; no expected answer substitutes for an actual run.

Prototype paired study: B2 mean/max 0.841/1.142 s; C0 0.443/0.617 s on P-core 0. Actual default-CLI paired confirmation: legacy route mean/max 1.984/4.344 s; C0 route 1.564/2.557 s on E-core 8. These allocations differ, so do not compare runtimes across the studies or infer universal speedups. The exact quality/certificate claim is conditional on geometry, not a statistical generalization from four cases.

The actual FastAPI job/export also returned 3 valid circle sets in 0.902 s. A default offline CLI run on official development input set_000286 returned 24 sets, 73.2551% utilization, in 114.517 s for the whole command. These are integration checks, not extra paired superiority evidence. Public web-worker checks are recorded separately and are not official submission-checker certification.

C0 applies only to one input type. All 1,000 audited official inputs have 6–16 types, so **this does not demonstrate a score improvement on the official dataset**. Its classical mathematical bounds are not claimed as new theorems. The search augmentations are implemented research hypotheses, not accepted scientific contributions.

Disable C0 with `SA_SPARROW_CERTIFICATES=0`. All other strategies require explicit research CLI/native flags. A failed optional certificate reverts to native search; a search failure is never called mathematical infeasibility.

## Rejected or deliberately unimplemented accelerators

A large SAT angle LUT and pose-only partial-loss memoization are not adopted. Current jagua already supplies broad-phase rejection and bounded partial-loss evaluation; correct cache keys would also need the layout, evaluation bound and GLS-weight state. No approximate LUT is a final validity criterion. The implemented E2 cache addresses the independently profiled Python validator instead. Native snapshot reuse uses upstream APIs; its roughly 13% construction-only microbenchmark reduction is not an end-to-end quality or runtime gain.

See `research/upgrades/benchmarks/SUMMARY.md`, per-study REPORT.md / paired.csv / seed-variance.csv, `final-evidence.json` and the regression report for every budget and negative result. Older first-statement-clock matrices are diagnostic; only explicitly externally anchored studies include observed top-level process/interpreter launch. Cold-start failures and deadline violations remain visible.

Release operational checks after the historical study snapshot: 46 Python + 4 Rust tests; default CLI 25 sets / 76.3074% / 113.818 s; actual API certificate/export and Stop; E8-trial/B3 research CLI 5-second smoke runs return 14/4 valid sets on examples/mixed.json. These are functional checks, not additional paired superiority claims. Source versions before/after the IO changes are recorded separately.
