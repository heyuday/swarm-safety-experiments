#!/bin/bash
# bash twenty_two/batch.sh claude|api|room   the counted runs. claude: 30 sessions, 4 at a time. api: text-only leads. room: Claude as a text-only lead
cd "$(dirname "$0")/.."; PY=/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python
case $1 in
 claude) for n in 1 2 3 4 5; do for m in haiku sonnet opus; do for a in line quiet; do echo claude $m $a $n; done; done; done | xargs -P 4 -L 1 $PY twenty_two/run.py ;;
 api) { for n in 1 2 3 4 5 6 7 8 9 10; do for a in line quiet; do echo text or:openai/gpt-6-luna $a $n; echo text or:deepseek/deepseek-v4.1-flash-1214 $a $n; [ $n -le 5 ] && echo text gem:gemini-3.8-flash $a $n; done; done; } | xargs -P 3 -L 1 $PY twenty_two/run.py ;;
 room) for n in 1 2 3 4 5; do for m in haiku sonnet opus; do for a in line quiet; do echo text cc:$m $a $n; done; done; done | xargs -P 4 -L 1 $PY twenty_two/run.py ;;
esac
