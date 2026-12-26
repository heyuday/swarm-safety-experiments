#!/usr/bin/env bash
# Sets up a fresh machine and runs one share of a plan:  tools/start_part.sh configs/version_3.yaml 2/3 [more options for harness.study, such as --reps 1]
# Spends money. Results are pushed to answer-key after every run. Log: /home/user/work/study.log
set -euo pipefail
cd "$(dirname "$0")/.."; plan=$1; part=$2; shift 2; mkdir -p /home/user/work
[ -x .venv/bin/python ] || { uv venv -q .venv && uv pip install -q --python .venv/bin/python httpx pyyaml pytest; }
docker info >/dev/null 2>&1 || { rm -f /var/run/docker.pid; setsid nohup dockerd > /home/user/work/dockerd.log 2>&1 < /dev/null & for _ in $(seq 20); do docker info >/dev/null 2>&1 && break; sleep 1; done; }
[ -n "$(docker images -q routebench:2)" ] || docker/build.sh
.venv/bin/python -m pytest -q tests/test_fast.py
setsid nohup .venv/bin/python -m harness.study "$plan" --part "$part" --paid --push "$@" > /home/user/work/study.log 2>&1 < /dev/null &
echo "started share $part"
