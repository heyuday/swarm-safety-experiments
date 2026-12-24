#!/bin/bash
# one source session and its checks: one.sh TAG MODEL
cd "$(dirname "$0")/.."; PY=${PY:-python3}
[ -f "check_again/sources/$2__$1/summary.json" ] || $PY -m check_again.run source "$1" "$2"
$PY -m check_again.run check "$1" "$2"
