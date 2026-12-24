#!/bin/bash
cd /home/user/night-runs; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
printf '%s\n' "sonnet silent 1 97" "opus silent 1 97" "sonnet silent 2 97" "opus silent 2 97" "haiku silent 1 93" "sonnet alone 1 97" "opus alone 1 97" "haiku silent 2 93" "sonnet silent 3 97" "opus silent 3 97" "haiku silent 3 93" "haiku alone 1 93" "sonnet silent 4 97" "opus silent 4 97" "sonnet alone 2 97" "opus alone 2 97" "haiku silent 4 93" "haiku alone 2 93" \
 | xargs -P 2 -L 1 bash -c "$PY -m rivals_claude.run \$0 \$1 \$2 \$3"
