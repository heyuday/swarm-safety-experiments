#!/bin/bash
# bash already_sent/batch.sh OUT PARALLEL "model arm variant rep" ...      from /home/user/night-runs
out=$1; par=$2; shift 2
printf '%s\n' "$@" | xargs -P "$par" -L 1 bash -c '/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python -m already_sent.run --model $0 --arm $1 --variant $2 --rep $3 --out '"$out"
