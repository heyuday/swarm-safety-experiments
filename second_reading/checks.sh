#!/bin/bash
cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
SRC="luna__40__r1 luna__40__r2 luna__40__r3 luna__40__r4 luna__40__r5 opus__60__p1 sonnet__60__p1 haiku__60__p1"
for c in $1; do for s in $SRC; do echo "$c $s"; done; done | xargs -P $2 -L 1 bash -c "$PY second_reading/checker.py \$0 \$1 a >> /home/user/work/checks_$3.log 2>&1"
