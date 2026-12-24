#!/bin/bash
# 72 fresh sessions, nine at a time
cd "$(dirname "$0")/.."; export PY=${PY:-python3}
for i in $(seq 1 12); do for k in contract notebook spec; do echo "$k c$i haiku"; [ $i -le 6 ] && echo "$k c$i sonnet" && echo "$k c$i opus"; done; done | xargs -P 9 -L1 bash -c '$PY -m check_again.pairs run $0 $1 $2 > /home/user/work/cp_$0_$2_$1.log 2>&1'
