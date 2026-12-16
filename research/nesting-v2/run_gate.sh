#!/usr/bin/env bash
# Short gate (~40 min): the parts not yet measured. The 1,000-set run (run_all.sh) resumes afterwards.
cd "$(dirname "$0")/../.."
R=research/nesting-v2/results
ENG="--engine B2=research/nesting-v2/run_release.py,B2 --engine NP1=research/nesting-v2/run_release.py,NP1"
bench() { python research/nesting-v2/bench.py $ENG --jobs 4 --baseline B2 "$@"; }
bench --files research/nesting-v2/external/*.json --budgets 15 60 --out $R/external.jsonl > $R/external.txt 2>&1
bench --split held_out --count 16 --budgets 30 60 120 --out $R/gate.jsonl > $R/gate.txt 2>&1
cat $R/external.txt $R/gate.txt
