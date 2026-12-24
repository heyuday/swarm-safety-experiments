#!/bin/bash
# 36 sessions with their checks, nine at a time
cd "$(dirname "$0")/.."; export PY
for i in $(seq 1 12); do for m in haiku sonnet opus; do echo "s$i $m"; done; done | xargs -P 9 -L1 bash -c 'check_again/one.sh $0 $1 > /home/user/work/ca_$1_$0.log 2>&1'
