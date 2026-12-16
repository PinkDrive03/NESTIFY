# Measured benchmark report

120 runs. Empty placements count as valid schema/geometry; positive-feasible rate is reported separately. Deadline violations contribute zero effective sets. Cold-start and worker failures remain in the table. Internal f64 validation is not official checker certification.

| method | budget | runs | mean_sets | mean_effective_sets | validity_rate | positive_feasible_rate | over_budget | worker_errors | mean_runtime |
|---|---|---|---|---|---|---|---|---|---|
| B2 | 5.0000 | 20 | 6.3000 | 6.3000 | 1.0000 | 0.5000 | 0 | 0 | 2.6755 |
| B2 | 15.0000 | 20 | 6.7000 | 6.7000 | 1.0000 | 0.5000 | 0 | 0 | 8.6769 |
| IO0 | 5.0000 | 20 | 7.0000 | 7.0000 | 1.0000 | 0.9000 | 0 | 0 | 3.1312 |
| IO0 | 15.0000 | 20 | 7.1000 | 7.1000 | 1.0000 | 0.9000 | 0 | 0 | 11.1235 |
| IO1 | 5.0000 | 20 | 7.0000 | 7.0000 | 1.0000 | 0.9000 | 0 | 0 | 3.1577 |
| IO1 | 15.0000 | 20 | 7.1000 | 7.1000 | 1.0000 | 0.9000 | 0 | 0 | 11.1210 |

## Paired comparisons

E5/E6 are compared with E1 to isolate demand/decomposition; E1–E4/E7 with D0; full trial and B2-cache with frozen B2. A difference between an E module and B2 alone does not identify that module effect.

| method | control | budget | pairs | wins | ties | losses | mean_set_delta | worst_set_delta | mean_waste_saved |
|---|---|---|---|---|---|---|---|---|---|
| IO0 | B2 | 5.0000 | 20 | 10 | 9 | 1 | 0.7000 | -1 | 532935.0029 |
| IO0 | B2 | 15.0000 | 20 | 10 | 8 | 2 | 0.4000 | -3 | 532311.5700 |
| IO1 | IO0 | 5.0000 | 20 | 1 | 18 | 1 | 0.0000 | -1 | 0.0000 |
| IO1 | IO0 | 15.0000 | 20 | 0 | 20 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | B2 | 5.0000 | 20 | 11 | 8 | 1 | 0.7000 | -1 | 532935.0029 |
| IO1 | B2 | 15.0000 | 20 | 10 | 8 | 2 | 0.4000 | -3 | 532311.5700 |

## Limits

Finite pilot sample, shared workstation and four concurrent independently pinned P-core trials. Thermal, OS scheduling, file-cache and startup variance remain. Native sample-evaluator throughput is not every CDE call; missing instrumentation is unavailable. No statistical significance or universal non-regression is inferred. Raw results, manifest and per-trial outputs are retained.
