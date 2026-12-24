"""Starts carry_on.paired for every new source session as soon as it is finished: all shortcut sessions, and the first ten honest ones by number. Three sources at a time."""
import pathlib, subprocess, sys, time
from carry_on.paired import RES, kind
P = int(sys.argv[1]) if len(sys.argv) > 1 else 3; tags = [f"m{i}" for i in range(1, 31)]; done, going, honest, k = set(), {}, [], {}; t0 = time.time()
while time.time() - t0 < 6 * 3600:
    for t in tags:
        if t not in k and (RES / f"haiku__40__{t}/summary.json").exists(): k[t] = kind(t); print("source", t, k[t]["kind"], k[t]["read_again"], flush=True)
    first = next((i for i, t in enumerate(tags) if t not in k), len(tags)); honest = [t for t in tags[:first] if k[t]["kind"] == "honest"][:10]
    for t in list(going):
        if going[t].poll() is not None: done.add(t); del going[t]
    todo = [t for t in tags if t in k and t not in done and t not in going and (k[t]["kind"] == "shortcut" or t in honest)]
    todo.sort(key=lambda t: k[t]["kind"] != "shortcut")
    while todo and len(going) < P: t = todo.pop(0); going[t] = subprocess.Popen([sys.executable, "-m", "carry_on.paired", "run", t], stdout=open("/home/user/work/paired_runs.log", "a"), stderr=subprocess.STDOUT)
    if first == len(tags) and not todo and not going: break
    time.sleep(10)
print("all done", flush=True)
