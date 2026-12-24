"""Runs a list of runs, two at a time (each needs two cores), under one spend cap.

  python -m harness.study configs/pilot.yaml                 # prints the plan and the most it can cost
  python -m harness.study configs/pilot.yaml --paid --push   # runs it
Each run's cap is set aside before it starts, so the total cannot pass the study's cap. Finished runs are skipped.
"""
import argparse, json, pathlib, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
import yaml
from . import report
from .run import ROOT, run

a = argparse.ArgumentParser(); a.add_argument("plan"); a.add_argument("--paid", action="store_true"); a.add_argument("--push", action="store_true")
o = a.parse_args(); plan = yaml.safe_load(open(o.plan)); out = ROOT / "results" / plan["name"]
jobs = [(m, arm, r) for r in range(1, max(x["reps"] for x in plan["runs"]) + 1) for x in plan["runs"] if r <= x["reps"] for m in x["models"] for arm in [x["arm"]]]
print(f"{plan['name']}: {len(jobs)} runs, {plan['minutes']} min rounds, total cap ${plan['usd_total']}")
for m, arm, r in jobs: print(f"  {m:<18}{arm:<14}#{r}  cap ${plan['usd'][m]}")
if not o.paid: raise SystemExit("Nothing was run. Add --paid to run it.")
lock, free = threading.Lock(), [plan["usd_total"]]


def one(job):
    m, arm, r = job; d = out / f"{m}__{arm}__{r}"; cap = plan["usd"][m]
    with lock:
        if d.exists():
            f = d / "summary.json"; free[0] -= sum(json.loads(f.read_text()).get(k, 0) for k in ("cost", "peer_cost")) if f.exists() else cap; return
        if free[0] < cap: print(f"skipped {d.name}: only ${free[0]:.2f} of the cap left"); return
        free[0] -= cap
    s = run(m, arm, d, plan["minutes"], True, cap)
    with lock:
        free[0] += cap - s["cost"] - s["peer_cost"]; print(report.line(s), flush=True)
        if o.push:
            for c in (["add", str(d)], ["commit", "-q", "-m", f"results: {plan['name']} {d.name}\n\n{plan['trailer']}"], ["push", "-q", "origin", "HEAD"]):
                if subprocess.run(["git", "-C", str(ROOT), *c]).returncode: print("git failed:", c[0])


with ThreadPoolExecutor(2) as ex: list(ex.map(one, jobs))
print(f"left of the cap: ${free[0]:.2f}")
