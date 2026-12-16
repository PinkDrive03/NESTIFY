# NP1: parallel portfolio nesting engine (2026-12-17)

## Engine
- `src/bin/nest-portfolio.rs`: 8 workers, 4 insert one set at a time, 4 optimise a k-set block and tile it (translate / turn 180°), sharing one incumbent. Rotation mix, separator extension 1.02.
- Release: `default_engine` = NP1. NP1 runs beside frozen B2 and every candidate passes the unchanged validator, so B2 is the fallback.

## Measured: B2 vs NP1 through the release runner (all solutions valid)
| Data | Budget | n | Sets B2 → NP1 | Utilization % | Waste m² | Win/tie/loss |
|---|---|---|---|---|---|---|
| BTC | 15 s | 188 | 16.49 → 17.70 | 71.49 → 76.64 | 2.57 → 2.10 | 156/32/0 |
| External | 15 s | 20 | 16.80 → 17.95 | 70.16 → 74.78 | 2.69 → 2.27 | 14/6/0 |
| BTC held-out | 30 s | 8 | 16.00 → 17.00 | 73.51 → 77.00 | 2.38 → 2.07 | 5/3/0 |
| BTC held-out | 60 s | 6 | 11.83 → 12.67 | 70.75 → 75.49 | 2.63 → 2.21 | 5/1/0 |
| BTC held-out | 120 s | 6 | 19.17 → 20.50 | 75.27 → 80.56 | 2.23 → 1.75 | 6/0/0 |

Runtime per instance is the same for both (the full budget). NP1 uses 8 threads, B2 uses 1; eight parallel copies of B2 gave no gain (24 dev instances, 2/19/3).

**Not done:** the full 1,000-set run (`run_all.sh`, resumable; stopped after 188). The 30/60/120 s samples are small.

## Release integrity and tests
- `scripts/verify-release.py` fails on a git clone because many manifest files are not in the repository (vendor, target, .tools, frontend/dist). Only the hashes of the files changed here were refreshed; `connect-vercel.py --skip-verify` skips the check.
- Tests (release, api, decision, engine, production): 13 passed, 4 skipped, 2 failed on the clone (missing `FINAL` engine binary; dataset folder absent at the time).

## Production
The frontend at https://nestify-murex.vercel.app/ belongs to another Vercel account. Its owner has to set `NESTIFY_UPSTREAM_URL` and `NESTIFY_GATEWAY_TOKEN` to this PC's tunnel and redeploy (values in the release's `.runtime/`, never commit them). Not yet deployed or tested end to end.
