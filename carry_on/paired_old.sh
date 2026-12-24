#!/bin/bash
# the old shortcut sessions, one source at a time; afterwards the new ones that the batch passed over because a script had written their file
cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
for t in r25 r18 r1 r4 r9 r11 r12 r15; do $PY -m carry_on.paired run $t; done
while pgrep -f carry_on.paired_batch > /dev/null; do sleep 15; done
for i in $(seq 1 30); do $PY -c "
import sys
from carry_on.paired import kind
sys.exit(kind('m$i')['kind'] != 'shortcut')" 2>/dev/null && $PY -m carry_on.paired run m$i; done; echo old done
