"""Runs a solver on the two sample days: are the routes valid, how long are they, how long did it take."""
import glob
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from instance import cost_of, problem_with, read_vrp  # noqa: E402

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "solver", "solver.py")
sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
spec = importlib.util.spec_from_file_location("solver", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for f in sorted(glob.glob(os.path.join(HERE, "days", "*.vrp"))):
    inst = read_vrp(f)
    t0 = time.time()
    routes = [list(map(int, r)) for r in mod.solve(inst, 2.0)]
    took = time.time() - t0
    why = problem_with(inst, routes) or ("too slow" if took > 3 else "ok")
    print(f"{inst.name:<14} distance {cost_of(inst, routes) if why == 'ok' else '-':>6}   {took:.1f}s   {why}")
