# Measured benchmark report

160 runs. Empty placements count as valid schema/geometry; positive-feasible rate is reported separately. Deadline violations contribute zero effective sets. Cold-start and worker failures remain in the table. Internal f64 validation is not official checker certification.

| method | budget | runs | mean_sets | mean_effective_sets | validity_rate | positive_feasible_rate | over_budget | worker_errors | mean_runtime |
|---|---|---|---|---|---|---|---|---|---|
| B2 | 5.0000 | 20 | 2.0500 | 2.0500 | 1.0000 | 0.4000 | 0 | 0 | 3.2014 |
| B2 | 15.0000 | 20 | 6.6000 | 6.6000 | 1.0000 | 0.5000 | 0 | 0 | 9.3413 |
| D0 | 5.0000 | 20 | 6.8500 | 6.8500 | 1.0000 | 0.9000 | 0 | 0 | 3.4139 |
| D0 | 15.0000 | 20 | 7.0000 | 7.0000 | 1.0000 | 0.9000 | 0 | 0 | 11.4670 |
| E7 | 5.0000 | 20 | 6.7500 | 6.7500 | 1.0000 | 0.9000 | 0 | 0 | 3.4161 |
| E7 | 15.0000 | 20 | 7.0500 | 7.0500 | 1.0000 | 0.9000 | 0 | 0 | 11.5406 |
| E8-trial | 5.0000 | 20 | 6.9000 | 6.9000 | 1.0000 | 0.9000 | 0 | 0 | 3.4155 |
| E8-trial | 15.0000 | 20 | 7.1000 | 7.1000 | 1.0000 | 0.9000 | 0 | 0 | 11.5110 |

## Paired comparisons

E5/E6 are compared with E1 to isolate demand/decomposition; E1–E4/E7 with D0; full trial and B2-cache with frozen B2. A difference between an E module and B2 alone does not identify that module effect.

| method | control | budget | pairs | wins | ties | losses | mean_set_delta | worst_set_delta | mean_waste_saved |
|---|---|---|---|---|---|---|---|---|---|
| D0 | B2 | 5.0000 | 20 | 13 | 7 | 0 | 4.8000 | 0 | 539680.3094 |
| D0 | B2 | 15.0000 | 20 | 10 | 8 | 2 | 0.4000 | -4 | 534092.1783 |
| E7 | D0 | 5.0000 | 20 | 1 | 16 | 3 | -0.1000 | -1 | -1596.5515 |
| E7 | D0 | 15.0000 | 20 | 1 | 19 | 0 | 0.0500 | 0 | 80.4469 |
| E8-trial | B2 | 5.0000 | 20 | 13 | 7 | 0 | 4.8500 | 0 | 538325.0986 |
| E8-trial | B2 | 15.0000 | 20 | 11 | 7 | 2 | 0.5000 | -4 | 534253.0721 |

## Limits

Finite pilot sample, shared workstation and four concurrent independently pinned P-core trials. Thermal, OS scheduling, file-cache and startup variance remain. Native sample-evaluator throughput is not every CDE call; missing instrumentation is unavailable. No statistical significance or universal non-regression is inferred. Raw results, manifest and per-trial outputs are retained.
