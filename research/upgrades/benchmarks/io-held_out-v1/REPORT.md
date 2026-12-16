# Measured benchmark report

30 runs. Empty placements count as valid schema/geometry; positive-feasible rate is reported separately. Deadline violations contribute zero effective sets. Cold-start and worker failures remain in the table. Internal f64 validation is not official checker certification.

| method | budget | runs | mean_sets | mean_effective_sets | validity_rate | positive_feasible_rate | over_budget | worker_errors | mean_runtime |
|---|---|---|---|---|---|---|---|---|---|
| B2 | 5.0000 | 2 | 8.0000 | 8.0000 | 1.0000 | 1.0000 | 0 | 0 | 3.7578 |
| B2 | 15.0000 | 2 | 8.0000 | 8.0000 | 1.0000 | 1.0000 | 0 | 0 | 13.6887 |
| B2 | 30.0000 | 2 | 8.5000 | 8.5000 | 1.0000 | 1.0000 | 0 | 0 | 27.1821 |
| B2 | 60.0000 | 2 | 9.0000 | 9.0000 | 1.0000 | 1.0000 | 0 | 0 | 54.2405 |
| B2 | 120.0000 | 2 | 9.0000 | 9.0000 | 1.0000 | 1.0000 | 0 | 0 | 112.1970 |
| IO0 | 5.0000 | 2 | 8.0000 | 8.0000 | 1.0000 | 1.0000 | 0 | 0 | 3.8980 |
| IO0 | 15.0000 | 2 | 8.0000 | 8.0000 | 1.0000 | 1.0000 | 0 | 0 | 13.6889 |
| IO0 | 30.0000 | 2 | 9.0000 | 9.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.2503 |
| IO0 | 60.0000 | 2 | 9.0000 | 9.0000 | 1.0000 | 1.0000 | 0 | 0 | 54.2016 |
| IO0 | 120.0000 | 2 | 9.0000 | 9.0000 | 1.0000 | 1.0000 | 0 | 0 | 112.2973 |
| IO1 | 5.0000 | 2 | 8.0000 | 8.0000 | 1.0000 | 1.0000 | 0 | 0 | 3.7335 |
| IO1 | 15.0000 | 2 | 8.5000 | 8.5000 | 1.0000 | 1.0000 | 0 | 0 | 13.6929 |
| IO1 | 30.0000 | 2 | 9.0000 | 9.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.2987 |
| IO1 | 60.0000 | 2 | 9.0000 | 9.0000 | 1.0000 | 1.0000 | 0 | 0 | 54.2122 |
| IO1 | 120.0000 | 2 | 9.0000 | 9.0000 | 1.0000 | 1.0000 | 0 | 0 | 112.1977 |

## Paired comparisons

E5/E6 are compared with E1 to isolate demand/decomposition; E1–E4/E7 with D0; full trial and B2-cache with frozen B2. A difference between an E module and B2 alone does not identify that module effect.

| method | control | budget | pairs | wins | ties | losses | mean_set_delta | worst_set_delta | mean_waste_saved |
|---|---|---|---|---|---|---|---|---|---|
| IO0 | B2 | 5.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO0 | B2 | 15.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO0 | B2 | 30.0000 | 2 | 1 | 1 | 0 | 0.5000 | 0 | 373751.8151 |
| IO0 | B2 | 60.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO0 | B2 | 120.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | IO0 | 5.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | IO0 | 15.0000 | 2 | 1 | 1 | 0 | 0.5000 | 0 | 373751.8151 |
| IO1 | IO0 | 30.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | IO0 | 60.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | IO0 | 120.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | B2 | 5.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | B2 | 15.0000 | 2 | 1 | 1 | 0 | 0.5000 | 0 | 373751.8151 |
| IO1 | B2 | 30.0000 | 2 | 1 | 1 | 0 | 0.5000 | 0 | 373751.8151 |
| IO1 | B2 | 60.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | B2 | 120.0000 | 2 | 0 | 2 | 0 | 0.0000 | 0 | 0.0000 |

## Limits

Finite pilot sample, shared workstation and four concurrent independently pinned P-core trials. Thermal, OS scheduling, file-cache and startup variance remain. Native sample-evaluator throughput is not every CDE call; missing instrumentation is unavailable. No statistical significance or universal non-regression is inferred. Raw results, manifest and per-trial outputs are retained.
