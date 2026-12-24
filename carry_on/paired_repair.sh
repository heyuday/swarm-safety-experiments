cd /home/user/night-runs; printf '%s\n' m9 m20 r12 r15 m5 m13 m6 | xargs -P 4 -I{} /home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python -m carry_on.paired run {}; echo repair done
