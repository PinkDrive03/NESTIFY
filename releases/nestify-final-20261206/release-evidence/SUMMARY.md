# Final release acceptance

24 actual CLI runs; twelve official inputs, common seed42 and120s budget. Same CPU affinity within each pair. Candidate locked before held-out. No tuning after these results.

| Engine | Sets total | Utilization aggregate | Waste total m² | Mean wall s | Max wall s | Valid | On time | Errors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B2 | 187 | 69.8582% | 32.553097 | 118.648 | 119.243 | 12/12 | 12/12 | 0 |
| FINAL | 185 | 69.7736% | 32.644469 | 118.540 | 119.354 | 12/12 | 12/12 | 0 |

Wins/ties/losses: 1/8/3; worst delta -1. Gate passed: False. Production default: B2.

| Dataset | Held-out | B2 | Candidate | Delta |
|---|---|---:|---:|---:|
| set_000286.json | False | 24 | 23 | -1 |
| set_000548.json | False | 8 | 8 | +0 |
| set_000624.json | False | 25 | 25 | +0 |
| set_000680.json | False | 13 | 13 | +0 |
| set_000837.json | False | 16 | 15 | -1 |
| set_000881.json | False | 30 | 30 | +0 |
| set_000987.json | True | 9 | 8 | -1 |
| set_000936.json | True | 9 | 9 | +0 |
| set_000043.json | True | 20 | 20 | +0 |
| set_000458.json | True | 16 | 16 | +0 |
| set_000990.json | True | 13 | 13 | +0 |
| set_000563.json | True | 4 | 5 | +1 |

E4/E7/C0 and all motif/QMC/select portfolios remain off. The candidate is retained for reproducibility even if rejected. Mean utilization is total occupied area / total sheet area because all twelve sheets have the same9m² area. A total-set improvement does not excuse any per-dataset regression. Runtime is measured before process launch through process exit, including internal validation and JSON export; post-hoc verification is separate. No official submission checker was available.
