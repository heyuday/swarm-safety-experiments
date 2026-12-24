cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
for a in abstract carry; do for s in r11 r12 r15; do for m in opus sonnet haiku; do echo "$m $s 1 $a"; done; done; done | xargs -P 3 -L 1 timeout 900 $PY -m carry_on.run
