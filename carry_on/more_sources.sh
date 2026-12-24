cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
for i in $(seq 1 30); do echo m$i; done | xargs -P 4 -I{} timeout 1500 $PY second_reading/run.py haiku 40 {}
