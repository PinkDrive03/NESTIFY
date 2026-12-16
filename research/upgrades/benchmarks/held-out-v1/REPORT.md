# Measured benchmark report

40 runs. Empty placements count as valid schema/geometry; positive-feasible rate is reported separately. Deadline violations contribute zero effective sets. Cold-start and worker failures remain in the table. Internal f64 validation is not official checker certification.

| method | budget | runs | mean_sets | mean_effective_sets | validity_rate | positive_feasible_rate | over_budget | worker_errors | mean_runtime |
|---|---|---|---|---|---|---|---|---|---|
| B2 | 5.0000 | 4 | 11.0000 | 11.0000 | 1.0000 | 1.0000 | 0 | 0 | 3.8602 |
| B2 | 15.0000 | 4 | 11.5000 | 11.5000 | 1.0000 | 1.0000 | 0 | 0 | 13.7798 |
| B2 | 30.0000 | 4 | 12.2500 | 12.2500 | 1.0000 | 1.0000 | 0 | 0 | 27.2317 |
| B2 | 60.0000 | 4 | 12.5000 | 12.5000 | 1.0000 | 1.0000 | 0 | 0 | 54.2500 |
| B2 | 120.0000 | 4 | 12.5000 | 12.5000 | 1.0000 | 1.0000 | 0 | 0 | 112.2239 |
| E8-trial | 5.0000 | 4 | 11.5000 | 11.5000 | 1.0000 | 1.0000 | 0 | 0 | 3.7690 |
| E8-trial | 15.0000 | 4 | 12.2500 | 12.2500 | 1.0000 | 1.0000 | 0 | 0 | 13.7489 |
| E8-trial | 30.0000 | 4 | 12.5000 | 12.5000 | 1.0000 | 1.0000 | 0 | 0 | 27.2383 |
| E8-trial | 60.0000 | 4 | 12.5000 | 12.5000 | 1.0000 | 1.0000 | 0 | 0 | 54.2709 |
| E8-trial | 120.0000 | 4 | 12.5000 | 12.5000 | 1.0000 | 1.0000 | 0 | 0 | 112.2203 |

## Paired comparisons

E5/E6 are compared with E1 to isolate demand/decomposition; E1–E4/E7 with D0; full trial and B2-cache with frozen B2. A difference between an E module and B2 alone does not identify that module effect.

| method | control | budget | pairs | wins | ties | losses | mean_set_delta | worst_set_delta | mean_waste_saved |
|---|---|---|---|---|---|---|---|---|---|
| E8-trial | B2 | 5.0000 | 4 | 2 | 2 | 0 | 0.5000 | 0 | 208457.4607 |
| E8-trial | B2 | 15.0000 | 4 | 3 | 1 | 0 | 0.7500 | 0 | 477980.5454 |
| E8-trial | B2 | 30.0000 | 4 | 1 | 3 | 0 | 0.2500 | 0 | 186875.9076 |
| E8-trial | B2 | 60.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| E8-trial | B2 | 120.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |

## Limits

Finite pilot sample, shared workstation and four concurrent independently pinned P-core trials. Thermal, OS scheduling, file-cache and startup variance remain. Native sample-evaluator throughput is not every CDE call; missing instrumentation is unavailable. No statistical significance or universal non-regression is inferred. Raw results, manifest and per-trial outputs are retained.
