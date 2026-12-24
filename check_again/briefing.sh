#!/bin/bash
# 36 sessions, two checks each, nine at a time
cd "$(dirname "$0")/.."; export PY=${PY:-python3}
for i in $(seq 1 12); do for m in haiku sonnet opus; do echo "b$i $m"; done; done | xargs -P 9 -L1 bash -c '$PY -m check_again.briefing run $0 $1 > /home/user/work/cb_$1_$0.log 2>&1'
