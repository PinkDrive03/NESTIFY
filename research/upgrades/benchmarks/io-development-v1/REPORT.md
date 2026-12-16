# Measured benchmark report

80 runs. Empty placements count as valid schema/geometry; positive-feasible rate is reported separately. Deadline violations contribute zero effective sets. Cold-start and worker failures remain in the table. Internal f64 validation is not official checker certification.

| method | budget | runs | mean_sets | mean_effective_sets | validity_rate | positive_feasible_rate | over_budget | worker_errors | mean_runtime |
|---|---|---|---|---|---|---|---|---|---|
| B2 | 5.0000 | 4 | 20.2500 | 20.2500 | 1.0000 | 1.0000 | 0 | 0 | 3.8768 |
| B2 | 15.0000 | 4 | 24.0000 | 24.0000 | 1.0000 | 1.0000 | 0 | 0 | 13.7553 |
| B2 | 30.0000 | 4 | 24.7500 | 24.7500 | 1.0000 | 1.0000 | 0 | 0 | 27.2525 |
| B2 | 60.0000 | 4 | 25.0000 | 25.0000 | 1.0000 | 1.0000 | 0 | 0 | 54.2615 |
| B2 | 120.0000 | 4 | 25.5000 | 25.5000 | 1.0000 | 1.0000 | 0 | 0 | 112.2709 |
| D0 | 5.0000 | 4 | 20.2500 | 20.2500 | 1.0000 | 1.0000 | 0 | 0 | 3.8132 |
| D0 | 15.0000 | 4 | 24.0000 | 24.0000 | 1.0000 | 1.0000 | 0 | 0 | 13.7968 |
| D0 | 30.0000 | 4 | 24.7500 | 24.7500 | 1.0000 | 1.0000 | 0 | 0 | 27.2731 |
| D0 | 60.0000 | 4 | 25.2500 | 25.2500 | 1.0000 | 1.0000 | 0 | 0 | 54.3686 |
| D0 | 120.0000 | 4 | 25.5000 | 25.5000 | 1.0000 | 1.0000 | 0 | 0 | 112.2598 |
| IO0 | 5.0000 | 4 | 20.7500 | 20.7500 | 1.0000 | 1.0000 | 0 | 0 | 3.8473 |
| IO0 | 15.0000 | 4 | 23.5000 | 23.5000 | 1.0000 | 1.0000 | 0 | 0 | 13.7489 |
| IO0 | 30.0000 | 4 | 24.5000 | 24.5000 | 1.0000 | 1.0000 | 0 | 0 | 27.2746 |
| IO0 | 60.0000 | 4 | 25.0000 | 25.0000 | 1.0000 | 1.0000 | 0 | 0 | 54.2474 |
| IO0 | 120.0000 | 4 | 25.5000 | 25.5000 | 1.0000 | 1.0000 | 0 | 0 | 112.2938 |
| IO1 | 5.0000 | 4 | 20.5000 | 20.5000 | 1.0000 | 1.0000 | 0 | 0 | 3.8856 |
| IO1 | 15.0000 | 4 | 23.5000 | 23.5000 | 1.0000 | 1.0000 | 0 | 0 | 13.7806 |
| IO1 | 30.0000 | 4 | 24.5000 | 24.5000 | 1.0000 | 1.0000 | 0 | 0 | 27.3876 |
| IO1 | 60.0000 | 4 | 25.0000 | 25.0000 | 1.0000 | 1.0000 | 0 | 0 | 54.3321 |
| IO1 | 120.0000 | 4 | 26.0000 | 26.0000 | 1.0000 | 1.0000 | 0 | 0 | 112.3788 |

## Paired comparisons

E5/E6 are compared with E1 to isolate demand/decomposition; E1–E4/E7 with D0; full trial and B2-cache with frozen B2. A difference between an E module and B2 alone does not identify that module effect.

| method | control | budget | pairs | wins | ties | losses | mean_set_delta | worst_set_delta | mean_waste_saved |
|---|---|---|---|---|---|---|---|---|---|
| D0 | B2 | 5.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| D0 | B2 | 15.0000 | 4 | 1 | 2 | 1 | 0.0000 | -1 | -4938.2481 |
| D0 | B2 | 30.0000 | 4 | 1 | 2 | 1 | 0.0000 | -1 | 0.0000 |
| D0 | B2 | 60.0000 | 4 | 1 | 3 | 0 | 0.2500 | 0 | 63738.4356 |
| D0 | B2 | 120.0000 | 4 | 1 | 2 | 1 | 0.0000 | -1 | -4938.2481 |
| IO0 | B2 | 5.0000 | 4 | 2 | 2 | 0 | 0.5000 | 0 | 127476.8712 |
| IO0 | B2 | 15.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -137353.3673 |
| IO0 | B2 | 30.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -68676.6837 |
| IO0 | B2 | 60.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| IO0 | B2 | 120.0000 | 4 | 1 | 2 | 1 | 0.0000 | -1 | -4938.2481 |
| IO0 | D0 | 5.0000 | 4 | 2 | 2 | 0 | 0.5000 | 0 | 127476.8712 |
| IO0 | D0 | 15.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -132415.1193 |
| IO0 | D0 | 30.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -68676.6837 |
| IO0 | D0 | 60.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -63738.4356 |
| IO0 | D0 | 120.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | IO0 | 5.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -63738.4356 |
| IO1 | IO0 | 15.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | IO0 | 30.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | IO0 | 60.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | IO0 | 120.0000 | 4 | 2 | 2 | 0 | 0.5000 | 0 | 137353.3673 |
| IO1 | B2 | 5.0000 | 4 | 1 | 3 | 0 | 0.2500 | 0 | 63738.4356 |
| IO1 | B2 | 15.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -137353.3673 |
| IO1 | B2 | 30.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -68676.6837 |
| IO1 | B2 | 60.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| IO1 | B2 | 120.0000 | 4 | 2 | 2 | 0 | 0.5000 | 0 | 132415.1193 |

## Limits

Finite pilot sample, shared workstation and four concurrent independently pinned P-core trials. Thermal, OS scheduling, file-cache and startup variance remain. Native sample-evaluator throughput is not every CDE call; missing instrumentation is unavailable. No statistical significance or universal non-regression is inferred. Raw results, manifest and per-trial outputs are retained.
