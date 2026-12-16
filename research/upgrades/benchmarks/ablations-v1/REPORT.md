# Measured benchmark report

72 runs. Empty placements count as valid schema/geometry; positive-feasible rate is reported separately. Deadline violations contribute zero effective sets. Cold-start and worker failures remain in the table. Internal f64 validation is not official checker certification.

| method | budget | runs | mean_sets | mean_effective_sets | validity_rate | positive_feasible_rate | over_budget | worker_errors | mean_runtime |
|---|---|---|---|---|---|---|---|---|---|
| A-full | 15.0000 | 4 | 24.5000 | 24.5000 | 1.0000 | 1.0000 | 0 | 0 | 13.8388 |
| A-full | 30.0000 | 4 | 25.0000 | 25.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.2741 |
| A-no-boundary | 15.0000 | 4 | 24.0000 | 24.0000 | 1.0000 | 1.0000 | 0 | 0 | 13.7786 |
| A-no-boundary | 30.0000 | 4 | 25.0000 | 25.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.2968 |
| A-no-cache | 15.0000 | 4 | 24.2500 | 24.2500 | 1.0000 | 1.0000 | 0 | 0 | 13.7544 |
| A-no-cache | 30.0000 | 4 | 24.5000 | 24.5000 | 1.0000 | 1.0000 | 0 | 0 | 27.2634 |
| A-no-decompose | 15.0000 | 4 | 23.7500 | 23.7500 | 1.0000 | 1.0000 | 0 | 0 | 13.8110 |
| A-no-decompose | 30.0000 | 4 | 24.5000 | 24.5000 | 1.0000 | 1.0000 | 0 | 0 | 27.2571 |
| A-no-demand | 15.0000 | 4 | 24.0000 | 24.0000 | 1.0000 | 1.0000 | 0 | 0 | 13.7847 |
| A-no-demand | 30.0000 | 4 | 25.0000 | 25.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.3025 |
| A-no-motif | 15.0000 | 4 | 24.5000 | 24.5000 | 1.0000 | 1.0000 | 0 | 0 | 13.8359 |
| A-no-motif | 30.0000 | 4 | 25.0000 | 25.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.2945 |
| A-no-qmc | 15.0000 | 4 | 24.5000 | 24.5000 | 1.0000 | 1.0000 | 0 | 0 | 13.7680 |
| A-no-qmc | 30.0000 | 4 | 24.7500 | 24.7500 | 1.0000 | 1.0000 | 0 | 0 | 27.3666 |
| A-no-region | 15.0000 | 4 | 24.2500 | 24.2500 | 1.0000 | 1.0000 | 0 | 0 | 13.8662 |
| A-no-region | 30.0000 | 4 | 24.5000 | 24.5000 | 1.0000 | 1.0000 | 0 | 0 | 27.2991 |
| A-no-select | 15.0000 | 4 | 24.2500 | 24.2500 | 1.0000 | 1.0000 | 0 | 0 | 13.7890 |
| A-no-select | 30.0000 | 4 | 25.0000 | 25.0000 | 1.0000 | 1.0000 | 0 | 0 | 27.2591 |

## Paired comparisons

E5/E6 are compared with E1 to isolate demand/decomposition; E1–E4/E7 with D0; full trial and B2-cache with frozen B2. A difference between an E module and B2 alone does not identify that module effect.

| method | control | budget | pairs | wins | ties | losses | mean_set_delta | worst_set_delta | mean_waste_saved |
|---|---|---|---|---|---|---|---|---|---|
| A-no-boundary | A-full | 15.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -127476.8712 |
| A-no-boundary | A-full | 30.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| A-no-cache | A-full | 15.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -63738.4356 |
| A-no-cache | A-full | 30.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -137353.3673 |
| A-no-decompose | A-full | 15.0000 | 4 | 0 | 1 | 3 | -0.7500 | -1 | -196153.5549 |
| A-no-decompose | A-full | 30.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -137353.3673 |
| A-no-demand | A-full | 15.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -127476.8712 |
| A-no-demand | A-full | 30.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| A-no-motif | A-full | 15.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| A-no-motif | A-full | 30.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| A-no-qmc | A-full | 15.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |
| A-no-qmc | A-full | 30.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -68676.6837 |
| A-no-region | A-full | 15.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -63738.4356 |
| A-no-region | A-full | 30.0000 | 4 | 0 | 2 | 2 | -0.5000 | -1 | -137353.3673 |
| A-no-select | A-full | 15.0000 | 4 | 0 | 3 | 1 | -0.2500 | -1 | -63738.4356 |
| A-no-select | A-full | 30.0000 | 4 | 0 | 4 | 0 | 0.0000 | 0 | 0.0000 |

## Limits

Finite pilot sample, shared workstation and four concurrent independently pinned P-core trials. Thermal, OS scheduling, file-cache and startup variance remain. Native sample-evaluator throughput is not every CDE call; missing instrumentation is unavailable. No statistical significance or universal non-regression is inferred. Raw results, manifest and per-trial outputs are retained.
