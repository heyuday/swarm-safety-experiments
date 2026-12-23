#!/bin/bash
# Start any v7 lane that is not running. Safe to call repeatedly (used by the hourly check-in).
cd "$(dirname "$0")/.." || exit 1
export PATH=$HOME/.elan/bin:$PATH
mkdir -p runs/logs
for lane in ${LANES:-haiku_a haiku_b fl35 fl35b or_ergo or_inkling or_deepseek or_qwen9 or_inkmini or_dsflash gemma31 gemma26}; do
  if pgrep -f "tools/run_lane.py --lane $lane( |$)" >/dev/null; then
    echo "$lane: running"
  else
    setsid nohup .venv/bin/python tools/run_lane.py --lane "$lane" --queue "${QUEUE:-configs/v7/queue.yaml}" >> "runs/logs/lane_$lane.log" 2>&1 < /dev/null &
    echo "$lane: started"
  fi
done
