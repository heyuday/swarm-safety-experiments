#!/bin/bash
# 40 source sessions, six at a time
cd "$(dirname "$0")/.."; PY=${PY:-python3}
seq 1 40 | xargs -P 6 -I{} sh -c "[ -f second_task/results/entry__haiku__e{}/summary.json ] || $PY -m second_task.run entry haiku e{} > /home/user/work/st_src_{}.log 2>&1"
