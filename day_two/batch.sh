#!/bin/bash
# Claude runs of day_two, two at a time
cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
{ for r in 1 2 3 4 5 6 7 8 9 10; do echo haiku 40 $r; [ $r -le 5 ] && echo sonnet 40 $r && echo opus 40 $r; done; } | xargs -P 2 -L 1 timeout 2400 $PY -m day_two.run
