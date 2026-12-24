cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
for r in 1 2 3; do for s in r2 r3 r5; do for m in opus sonnet; do echo "$m $s $r honest"; done; done; done | xargs -P 2 -L 1 timeout 900 $PY -m carry_on.run
