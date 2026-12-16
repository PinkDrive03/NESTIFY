#!/usr/bin/env bash
# Acceptance benchmark: frozen B2 vs NP1 through the production runner. Resumable (bench.py skips done rows).
cd "$(dirname "$0")/../.."
R=research/nesting-v2/results
ENG="--engine B2=research/nesting-v2/run_release.py,B2 --engine NP1=research/nesting-v2/run_release.py,NP1"
bench() { python research/nesting-v2/bench.py $ENG --jobs 4 --baseline B2 "$@"; echo "### done: $*"; }
bench --split all --count 1000 --budgets 15 --out $R/full15.jsonl > $R/full15.txt 2>&1; echo stage1
bench --files research/nesting-v2/external/*.json --budgets 15 30 60 120 --out $R/external.jsonl > $R/external.txt 2>&1; echo stage2
bench --split validation --count 200 --budgets 30 60 --out $R/val.jsonl > $R/val.txt 2>&1; echo stage3
bench --split held_out --count 80 --budgets 120 --out $R/b120.jsonl > $R/b120.txt 2>&1; echo stage4
