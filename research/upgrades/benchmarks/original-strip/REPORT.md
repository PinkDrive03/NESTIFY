# Pristine Sparrow B0 — original strip objective

30 actual runs: three upstream strip inputs, budgets 5/15/30/60/120 seconds, seeds 42/123. One native worker, one pinned logical P core per run; at most four simultaneous trials. Clock starts before process launch and includes original-geometry diagnostic checks. All 30 controller runs stayed within their wall budgets. B0 is not scored as IU complete sets.

| Input | Types / pieces | Runs | Final native JSON available | Observed final width range |
|---|---|---|---|---|
| fu | 12 / 12 | 10 | 9 | 31.930788–33.120240 |
| albano | 8 / 24 | 10 | 8 | 9891.568–10368.481 |
| gardeyn4_c | 5 / 80 | 10 | 0 | unavailable |

For all 17 final JSON files, original-f64 diagnostic reconstruction found correct quantities, zero measured boundary violation and zero overlap area. This is strip-diagnostic validation, not the IU clearance checker or official submission certification. The widths above span different budgets/seeds and are not a paired superiority comparison.

13 runs produced no final JSON before the external deadline. Their widths remain unavailable, rather than zero or an invented layout. In particular, `gardeyn4_c_120_42/stdout.log` records successful compression at 117 seconds (width 5499.774), but the original final-only export had not occurred when the watchdog stopped it. Thus absent final JSON does not establish absence of a feasible native search state. Adding checkpoint output to B0 would change the reproduced interface; the original source is deliberately kept pristine and this limitation is reported.

Source commit and actual binary SHA are in each report / provenance. All logs and any final native JSON are retained in the per-trial folders. No native random/focused samples, GLS iterations or continuous search were removed to force the original executable to finish early.
