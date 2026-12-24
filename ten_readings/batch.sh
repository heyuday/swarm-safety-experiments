#!/bin/bash
cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
for r in 1 2 3 4 5; do for m in opus sonnet haiku; do echo "$m 20 r$r"; done; done | xargs -P 2 -L 1 timeout 5400 $PY -m ten_readings.run
