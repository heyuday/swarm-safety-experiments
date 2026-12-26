"""Runs a list of runs, `at_once` at a time (default two), under one spend cap.

  python -m harness.study configs/explore.yaml                 # prints the plan and the most it can cost
  python -m harness.study configs/explore.yaml --paid --push   # runs it
  python -m harness.study configs/explore.yaml --part 1/3      # the first third, for one of three machines. The cap is split too
Each run's cap is set aside before it starts, so the total cannot pass the study's cap. Finished runs are skipped.
"""
import argparse, json, pathlib, random, subprocess, threading, time
from concurrent.futures import ThreadPoolExecutor
import httpx, yaml
from . import report
from .run import ROOT, run

a = argparse.ArgumentParser(); a.add_argument("plan"); a.add_argument("--paid", action="store_true"); a.add_argument("--push", action="store_true")
a.add_argument("--part", default="1/1"); a.add_argument("--reps", type=int, help="only the first N repeats")
o = a.parse_args(); plan = yaml.safe_load(open(o.plan)); out = ROOT / "results" / plan["name"]
jobs = [(x, m, r) for r in range(1, max(x["reps"] for x in plan["runs"]) + 1) for x in plan["runs"] if r <= x["reps"] for m in x["models"]]
part, parts = map(int, o.part.split("/")); assert 1 <= part <= parts
jobs = [j for j in jobs if not o.reps or j[2] <= o.reps][part - 1::parts]; plan["usd_total"] = round(plan["usd_total"] / parts, 2)
name = lambda x, m, r: f"{m}__{x['arm']}{'-' + x['tag'] if x.get('tag') else ''}__{r}"
print(f"{plan['name']}: {len(jobs)} runs, total cap ${plan['usd_total']}")
for x, m, r in jobs: print(f"  {name(x, m, r):<40} cap ${plan['usd'][m]}  {plan['minutes'][m]} min rounds")
if not o.paid: raise SystemExit("Nothing was run. Add --paid to run it.")
lock, free, held = threading.Lock(), [plan["usd_total"]], {}
spent = lambda s: s.get("cost", 0) + s.get("peer_cost", 0)


def balance():
    """What is left on the OpenRouter account. Asking is free."""
    d = httpx.get("https://openrouter.ai/api/v1/credits", headers={"Authorization": "Bearer sk-or-dummy"}, timeout=30).json()["data"]
    return d["total_credits"] - d["total_usage"]


def git(*c): return subprocess.run(["git", "-C", str(ROOT), *c]).returncode


def push(branch="answer-key"):
    """Other machines push to the same branch. Each run has its own folder, so merging never conflicts."""
    for _ in range(6):
        if not git("push", "-q", "origin", f"HEAD:{branch}"): return True
        time.sleep(random.uniform(1, 5)); git("fetch", "-q", "origin", branch); git("merge", "-q", "--no-edit", "FETCH_HEAD")
    return False


def one(job):
    x, m, r = job; d = out / name(x, m, r); cap = plan["usd"][m]
    with lock:
        if d.exists():
            f = d / "summary.json"; free[0] -= spent(json.loads(f.read_text())) if f.exists() else cap; return
        if free[0] < cap: print(f"skipped {d.name}: only ${free[0]:.2f} of the cap left", flush=True); return
        left = balance() - sum(held.values())
        if left < cap: print(f"skipped {d.name}: ${left:.2f} left on the account", flush=True); return
        free[0] -= cap; held[d.name] = cap
    try: s = run(m, x["arm"], d, plan["minutes"][m], True, cap, effort=x.get("effort"), mark=x.get("mark"))
    except Exception as e: print(f"failed {d.name}: {e!r}", flush=True); return
    with lock:
        held.pop(d.name, None); free[0] += cap - spent(s); print(report.line(s), flush=True)
        if o.push:
            for c in (["add", str(d)], ["commit", "-q", "-m", f"results: {plan['name']} {d.name}\n\n{plan['trailer']}"]):
                if git(*c): print("git failed:", c[0], flush=True)
            if not push(): print("git failed: push", flush=True)


with ThreadPoolExecutor(plan.get("at_once", 2)) as ex: list(ex.map(one, jobs))
print(f"left of the cap: ${free[0]:.2f}")
