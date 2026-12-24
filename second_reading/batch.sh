#!/bin/bash
# batch.sh KIND N PARALLEL  then lines "model tag" on stdin
cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
xargs -P "$3" -L 1 bash -c "$PY second_reading/run.py \$0 $2 \$1 $1 > /home/user/work/${1}_\$0_\$1.log 2>&1"
