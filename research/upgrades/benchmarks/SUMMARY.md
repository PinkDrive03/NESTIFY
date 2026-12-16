# Upgrade evidence index

1192 measured upgrade trials; 6 distinct official IU inputs. The 1,000-input audit is metadata analysis, not 1,000-instance solver benchmarking.

| Study | Runs | Invalid JSON geometry | Over wall budget | Worker errors |
|---|---:|---:|---:|---:|
| development-v3 | 260 | 0 | 4 | 7 |
| validation-v1 | 80 | 0 | 0 | 0 |
| stress-v1 | 160 | 0 | 0 | 0 |
| held-out-v1 | 40 | 0 | 0 | 0 |
| ablations-v1 | 72 | 0 | 0 | 0 |
| io-development-v1 | 80 | 0 | 0 | 0 |
| io-validation-v1 | 30 | 0 | 0 | 0 |
| io-stress-v1 | 120 | 0 | 0 | 0 |
| io-held_out-v1 | 30 | 0 | 0 | 0 |
| strict-primary-v1 | 130 | 0 | 0 | 0 |

All exported IU/stress outputs were revalidated from their decimal JSON. Empty placements are valid with n=0; validity alone does not establish positive feasibility or operational success. Per-study REPORT.md / CSV files retain all budgets, paired wins/ties/losses, waste, utilization, memory, first/best time, seed variance and available native sample-evaluation counters.

## Strict primary repeat

One official development input, two seeds, all five budgets, externally anchored process clock. These data do not establish broad superiority.

| Method | Budget | Runs | Mean sets | Mean wall seconds | Over budget | Errors |
|---|---:|---:|---:|---:|---:|---:|
| B1 | 5 | 2 | 11.50 | 3.817 | 0 | 0 |
| B1 | 15 | 2 | 23.50 | 13.818 | 0 | 0 |
| B1 | 30 | 2 | 24.00 | 27.280 | 0 | 0 |
| B1 | 60 | 2 | 24.00 | 54.331 | 0 | 0 |
| B1 | 120 | 2 | 24.00 | 112.283 | 0 | 0 |
| B2 | 5 | 2 | 19.50 | 3.791 | 0 | 0 |
| B2 | 15 | 2 | 23.00 | 13.796 | 0 | 0 |
| B2 | 30 | 2 | 23.50 | 27.279 | 0 | 0 |
| B2 | 60 | 2 | 24.00 | 54.268 | 0 | 0 |
| B2 | 120 | 2 | 24.00 | 112.273 | 0 | 0 |
| B2-cache | 5 | 2 | 18.50 | 3.865 | 0 | 0 |
| B2-cache | 15 | 2 | 23.00 | 13.830 | 0 | 0 |
| B2-cache | 30 | 2 | 24.00 | 27.280 | 0 | 0 |
| B2-cache | 60 | 2 | 24.00 | 54.391 | 0 | 0 |
| B2-cache | 120 | 2 | 24.00 | 112.234 | 0 | 0 |
| B3 | 5 | 2 | 0.00 | 3.750 | 0 | 0 |
| B3 | 15 | 2 | 0.00 | 13.682 | 0 | 0 |
| B3 | 30 | 2 | 0.00 | 27.215 | 0 | 0 |
| B3 | 60 | 2 | 0.00 | 54.226 | 0 | 0 |
| B3 | 120 | 2 | 1.00 | 112.224 | 0 | 0 |
| D0 | 5 | 2 | 19.50 | 3.781 | 0 | 0 |
| D0 | 15 | 2 | 22.00 | 13.786 | 0 | 0 |
| D0 | 30 | 2 | 23.50 | 27.322 | 0 | 0 |
| D0 | 60 | 2 | 24.00 | 54.292 | 0 | 0 |
| D0 | 120 | 2 | 24.00 | 112.340 | 0 | 0 |
| E1 | 5 | 2 | 19.00 | 3.747 | 0 | 0 |
| E1 | 15 | 2 | 22.00 | 13.798 | 0 | 0 |
| E1 | 30 | 2 | 23.00 | 27.315 | 0 | 0 |
| E1 | 60 | 2 | 23.50 | 54.303 | 0 | 0 |
| E1 | 120 | 2 | 24.00 | 112.304 | 0 | 0 |
| E2 | 5 | 2 | 19.00 | 3.734 | 0 | 0 |
| E2 | 15 | 2 | 22.00 | 13.871 | 0 | 0 |
| E2 | 30 | 2 | 23.00 | 27.282 | 0 | 0 |
| E2 | 60 | 2 | 24.00 | 54.310 | 0 | 0 |
| E2 | 120 | 2 | 24.50 | 112.265 | 0 | 0 |
| E3 | 5 | 2 | 19.50 | 3.926 | 0 | 0 |
| E3 | 15 | 2 | 22.50 | 13.778 | 0 | 0 |
| E3 | 30 | 2 | 23.50 | 27.318 | 0 | 0 |
| E3 | 60 | 2 | 24.00 | 54.264 | 0 | 0 |
| E3 | 120 | 2 | 24.00 | 112.291 | 0 | 0 |
| E4 | 5 | 2 | 19.00 | 3.845 | 0 | 0 |
| E4 | 15 | 2 | 23.50 | 13.792 | 0 | 0 |
| E4 | 30 | 2 | 23.00 | 27.273 | 0 | 0 |
| E4 | 60 | 2 | 24.00 | 54.392 | 0 | 0 |
| E4 | 120 | 2 | 25.00 | 112.299 | 0 | 0 |
| E5 | 5 | 2 | 19.00 | 3.739 | 0 | 0 |
| E5 | 15 | 2 | 22.00 | 13.787 | 0 | 0 |
| E5 | 30 | 2 | 23.00 | 27.310 | 0 | 0 |
| E5 | 60 | 2 | 24.00 | 54.297 | 0 | 0 |
| E5 | 120 | 2 | 24.00 | 112.287 | 0 | 0 |
| E6 | 5 | 2 | 19.00 | 3.818 | 0 | 0 |
| E6 | 15 | 2 | 22.50 | 13.772 | 0 | 0 |
| E6 | 30 | 2 | 23.00 | 27.304 | 0 | 0 |
| E6 | 60 | 2 | 24.00 | 54.351 | 0 | 0 |
| E6 | 120 | 2 | 24.00 | 112.267 | 0 | 0 |
| E7 | 5 | 2 | 19.50 | 3.906 | 0 | 0 |
| E7 | 15 | 2 | 22.50 | 13.783 | 0 | 0 |
| E7 | 30 | 2 | 23.50 | 27.308 | 0 | 0 |
| E7 | 60 | 2 | 24.00 | 54.304 | 0 | 0 |
| E7 | 120 | 2 | 24.00 | 112.295 | 0 | 0 |
| E8-trial | 5 | 2 | 19.00 | 3.809 | 0 | 0 |
| E8-trial | 15 | 2 | 23.00 | 13.783 | 0 | 0 |
| E8-trial | 30 | 2 | 23.50 | 27.314 | 0 | 0 |
| E8-trial | 60 | 2 | 24.00 | 54.315 | 0 | 0 |
| E8-trial | 120 | 2 | 24.50 | 112.260 | 0 | 0 |

## Conditional boundary certificates

| Study / method | Runs | Invalid | Late | Mean seconds | Max seconds |
|---|---:|---:|---:|---:|---:|
| certificates-v1 / B2 | 40 | 0 | 0 | 0.841 | 1.142 |
| certificates-v1 / C0 | 40 | 0 | 0 | 0.443 | 0.617 |
| integrated-certificates-v1 / M4+C0 | 40 | 0 | 0 | 1.564 | 2.557 |
| integrated-certificates-v1 / M4-legacy-route | 40 | 0 | 0 | 1.984 | 4.344 |

Standalone certificate comparisons used P-core 0; actual default-CLI integration comparisons used E-core 8. Compare methods within a study, not runtimes across those two hardware allocations. Each contains four independent exact-fit cases, five budgets and two seeds. C0 applies only when a proved upper bound is attained; the audited official multi-type inputs are outside its single-type scope.

## Interpretation

Defaults are locked in default-selection-lock.json. C0 is conditionally accepted; no experimental search portfolio replaces B2. IO selection was locked before its held-out run, with neither IO0 nor IO1 eligible. Held-out results are reporting/confirmation only. All module variants remain available for reproducibility with explicit flags.

The older first-Python-statement development/validation matrices remain diagnostic and are not relabeled as including top-level interpreter launch. The strict primary, ablation, IO and later stress/held-out clocks start in the external controller. B0 uses a separate strip objective; its 17 available final JSON files and 13 missing final exports are documented in original-strip/REPORT.md.

No official submission-checker executable was available. Internal original-f64 validation and local runs of the public web worker do not confer official checker certification. Native sample-evaluator throughput is a measured proxy, not a count of every CDE query; missing counters remain unavailable.
