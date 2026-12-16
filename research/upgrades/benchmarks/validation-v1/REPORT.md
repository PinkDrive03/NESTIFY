# Measured benchmark report

80 runs. Empty placements count as valid schema/geometry; positive-feasible rate is reported separately. Deadline violations contribute zero effective sets. Cold-start and worker failures remain in the table. Internal f64 validation is not official checker certification.

| method | budget | runs | mean_sets | mean_effective_sets | validity_rate | positive_feasible_rate | over_budget | worker_errors | mean_runtime |
|---|---|---|---|---|---|---|---|---|---|
| B2 | 5.0000 | 4 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0 | 0 | 3.7124 |
| B2 | 15.0000 | 4 | 17.5000 | 17.5000 | 1.0000 | 1.0000 | 0 | 0 | 14.0431 |
| B2 | 30.0000 | 4 | 20.0000 | 20.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.6306 |
| B2 | 60.0000 | 4 | 20.5000 | 20.5000 | 1.0000 | 1.0000 | 0 | 0 | 54.9081 |
| B2 | 120.0000 | 4 | 21.0000 | 21.0000 | 1.0000 | 1.0000 | 0 | 0 | 112.8078 |
| B2-cache | 5.0000 | 4 | 2.0000 | 2.0000 | 1.0000 | 0.2500 | 0 | 0 | 3.7611 |
| B2-cache | 15.0000 | 4 | 18.5000 | 18.5000 | 1.0000 | 1.0000 | 0 | 0 | 14.0748 |
| B2-cache | 30.0000 | 4 | 20.0000 | 20.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.7601 |
| B2-cache | 60.0000 | 4 | 20.7500 | 20.7500 | 1.0000 | 1.0000 | 0 | 0 | 54.6752 |
| B2-cache | 120.0000 | 4 | 21.5000 | 21.5000 | 1.0000 | 1.0000 | 0 | 0 | 112.8116 |
| D0 | 5.0000 | 4 | 7.2500 | 7.2500 | 1.0000 | 0.7500 | 0 | 0 | 3.9338 |
| D0 | 15.0000 | 4 | 16.7500 | 16.7500 | 1.0000 | 1.0000 | 0 | 0 | 14.1065 |
| D0 | 30.0000 | 4 | 18.2500 | 18.2500 | 1.0000 | 1.0000 | 0 | 0 | 27.5937 |
| D0 | 60.0000 | 4 | 19.2500 | 19.2500 | 1.0000 | 1.0000 | 0 | 0 | 54.9172 |
| D0 | 120.0000 | 4 | 20.5000 | 20.5000 | 1.0000 | 1.0000 | 0 | 0 | 112.6893 |
| E8-trial | 5.0000 | 4 | 4.7500 | 4.7500 | 1.0000 | 0.5000 | 0 | 0 | 3.8388 |
| E8-trial | 15.0000 | 4 | 17.5000 | 17.5000 | 1.0000 | 1.0000 | 0 | 0 | 14.1287 |
| E8-trial | 30.0000 | 4 | 19.2500 | 19.2500 | 1.0000 | 1.0000 | 0 | 0 | 27.7182 |
| E8-trial | 60.0000 | 4 | 20.0000 | 20.0000 | 1.0000 | 1.0000 | 0 | 0 | 54.7308 |
| E8-trial | 120.0000 | 4 | 20.5000 | 20.5000 | 1.0000 | 1.0000 | 0 | 0 | 112.7088 |

## Paired comparisons

E5/E6 are compared with E1 to isolate demand/decomposition; E1–E4/E7 with D0; full trial and B2-cache with frozen B2. A difference between an E module and B2 alone does not identify that module effect.

| method | control | budget | pairs | wins | ties | losses | mean_set_delta | worst_set_delta | mean_waste_saved |
|---|---|---|---|---|---|---|---|---|---|
| D0 | B2 | 5.0000 | 4 | 3 | 1 | 0 | 7.2500 | 0 | 2179879.1372 |
| D0 | B2 | 15.0000 | 4 | 0 | 2 | 2 | -0.7500 | -2 | -161244.4440 |
| D0 | B2 | 30.0000 | 4 | 0 | 1 | 3 | -1.7500 | -3 | -445257.3521 |
| D0 | B2 | 60.0000 | 4 | 0 | 2 | 2 | -1.2500 | -3 | -268740.7400 |
| D0 | B2 | 120.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -107496.2960 |
| E8-trial | B2 | 5.0000 | 4 | 2 | 2 | 0 | 4.7500 | 0 | 1642397.6573 |
| E8-trial | B2 | 15.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| E8-trial | B2 | 30.0000 | 4 | 0 | 2 | 2 | -0.7500 | -2 | -161244.4440 |
| E8-trial | B2 | 60.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -107496.2960 |
| E8-trial | B2 | 120.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -107496.2960 |
| B2-cache | B2 | 5.0000 | 4 | 1 | 3 | 0 | 2.0000 | 0 | 982147.7132 |
| B2-cache | B2 | 15.0000 | 4 | 2 | 2 | 0 | 1.0000 | 0 | 214992.5920 |
| B2-cache | B2 | 30.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| B2-cache | B2 | 60.0000 | 4 | 1 | 3 | 0 | 0.2500 | 0 | 53748.1480 |
| B2-cache | B2 | 120.0000 | 4 | 2 | 2 | 0 | 0.5000 | 0 | 107496.2960 |

## Limits

Finite pilot sample, shared workstation and four concurrent independently pinned P-core trials. Thermal, OS scheduling, file-cache and startup variance remain. Native sample-evaluator throughput is not every CDE call; missing instrumentation is unavailable. No statistical significance or universal non-regression is inferred. Raw results, manifest and per-trial outputs are retained.
