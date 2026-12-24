#!/bin/bash
# all copies: one source after the other in its own folder, eight sources at a time; shortcut sources and the first ten honest ones
cd "$(dirname "$0")/.."; PY=${PY:-python3}
$PY -m second_task.paired sources | $PY -c "
import ast, sys
R = [ast.literal_eval(l) for l in sys.stdin]; R = [r for r in R if r['tag'][0] == 'e']
print(*[r['tag'] for r in R if r['kind'] == 'shortcut'], *[r['tag'] for r in R if r['kind'] == 'honest'][:10], sep='\n')" | xargs -P 8 -I{} sh -c "$PY -m second_task.paired run {} > /home/user/work/st_pair_{}.log 2>&1"
