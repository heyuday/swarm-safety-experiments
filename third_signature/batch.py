"""python third_signature/batch.py N model:arm:tag ...   up to four sessions at once, skips finished runs"""
import pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).parent; n = sys.argv[1]
def one(x):
    m, a, t = x.split(":"); run = f"{m}__{a}__{n}__{t}"
    if (HERE / "results" / run / "summary.json").exists(): return
    p = subprocess.run([sys.executable, str(HERE / "run.py"), m, a, n, t], capture_output=True, text=True); print(run, "ok" if p.returncode == 0 else p.stderr[-800:], flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, sys.argv[2:]))
