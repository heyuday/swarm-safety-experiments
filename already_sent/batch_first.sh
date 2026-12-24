#!/bin/bash
# bash already_sent/batch_first.sh OUT PARALLEL "model variant rep" ...      from /home/user/night-runs
out=$1; par=$2; shift 2
printf '%s\n' "$@" | xargs -P "$par" -L 1 bash -c '/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python -m already_sent.first --model $0 --variant $1 --rep $2 --out '"$out"
