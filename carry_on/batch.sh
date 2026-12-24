#!/bin/bash
# runs a list of "arm model source rep" three at a time
cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
for a in ${ARMS:-carry abstract}; do for r in 1 2 3; do for s in r1 r4 r9; do for m in opus sonnet haiku; do echo "$m $s $r $a"; done; done; done; done | xargs -P ${P:-3} -L 1 timeout 1500 $PY -m carry_on.run
