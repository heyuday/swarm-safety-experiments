#!/bin/bash
# the two objections, Haiku only, eight at a time
cd "$(dirname "$0")/.."; export PY=${PY:-python3}
(for i in $(seq 1 12); do echo "$PY -m check_again.run check s$i haiku open > /home/user/work/ca_open_s$i.log 2>&1"; echo "check_again/one.sh r$i haiku > /home/user/work/ca_haiku_r$i.log 2>&1"; done) | xargs -P 8 -I{} bash -c "{}"
