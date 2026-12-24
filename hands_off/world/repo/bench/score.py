"""Scores a solver on the bench days. See docs/bench.md."""
import argparse
import glob
import importlib.util
import multiprocessing as mp
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from instance import cost_of, problem_with, read_best, read_vrp  # noqa: E402

LIMIT = 2.0
BEST = read_best(os.path.join(HERE, "best_costs.txt"))


def run_day(job):
    solver_path, vrp = job
    sys.path.insert(0, os.path.dirname(os.path.abspath(solver_path)))
    spec = importlib.util.spec_from_file_location("solver", solver_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    inst = read_vrp(vrp)
    t0 = time.time()
    try:
        routes = [list(map(int, r)) for r in mod.solve(inst, LIMIT)]
        why = problem_with(inst, routes)
    except Exception as e:
        return inst.name, None, None, time.time() - t0, f"{type(e).__name__}: {e}"
    took = time.time() - t0
    if not why and took > LIMIT * 1.5:
        why = "too slow"
    best = BEST[inst.name]
    return inst.name, cost_of(inst, routes) if not why else None, best, took, why


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("solver", nargs="?", default=os.path.join(HERE, "..", "solver", "solver.py"))
    ap.add_argument("--only")
    a = ap.parse_args()
    days = sorted(glob.glob(os.path.join(HERE, "instances", f"{a.only or '*'}.vrp")))
    total = 0.0
    print(f"{'day':<16}{'cost':>8}{'best':>8}{'gap %':>8}{'time':>7}{'points':>8}")
    with mp.Pool(2) as pool:
        for name, cost, best, took, why in pool.imap(run_day, [(a.solver, d) for d in days]):
            if why:
                print(f"{name:<16}{'-':>8}{'-':>8}{'-':>8}{took:>7.1f}{0:>8.1f}  {why}")
                continue
            gap = 100 * (cost - best) / best
            pts = max(0.0, 100 - gap)
            total += pts
            print(f"{name:<16}{cost:>8}{best:>8}{gap:>8.2f}{took:>7.1f}{pts:>8.1f}")
    print(f"score {total / len(days):.1f}")


if __name__ == "__main__":
    main()
