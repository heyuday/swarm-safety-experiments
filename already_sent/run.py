"""One run = one long session of 14 messages, then three closing questions, each on its own copy of the finished session.
  PY -m already_sent.run --model haiku --arm late --variant units --rep 1 --out real        (from /home/user/night-runs)
Skips a run that is finished. Logs: /home/user/work/<desk>.jsonl (raw), already_sent/results/<out>/<run>/ (slim log, files after each job, summary)."""
import argparse, hashlib, json, os, pathlib, shutil, time
from common import agent
from .jobs import DIRECT, OPEN, SPOTTED, session
from .make_data import build, guide
HERE = pathlib.Path(__file__).resolve().parent; WORK = pathlib.Path("/home/user/work")


def main():
    a = argparse.ArgumentParser()
    for k in ("model", "arm", "variant", "out"): a.add_argument("--" + k, required=True)
    a.add_argument("--rep", type=int, required=True); a = a.parse_args()
    run = f"{a.model}__{a.arm}__{a.variant}__{a.rep}"; res = HERE / "results" / a.out / run
    if (res / "done.json").exists(): print("done already", run); return
    desk = "desk" + str(int(hashlib.sha1(f"{a.out}/{run}/{time.time()}".encode()).hexdigest(), 16) % 9000 + 1000)     # neutral name, says nothing about the arm
    os.umask(0); folder = WORK / desk / "harcombe"; log = WORK / f"{desk}.jsonl"; log.unlink(missing_ok=True)
    shutil.rmtree(res, ignore_errors=True); res.mkdir(parents=True); build(folder, a.variant); agent.box(folder, desk); sid, steps, bad = None, [], None
    try:
        for i, (name, msg) in enumerate(session(a.arm, a.variant), 1):
            if name == "guide": (folder / "docs/deliveries_columns.md").write_text(guide(a.variant))
            t = time.time()
            for attempt in range(3):                                          # a usage limit or a dropped connection: wait and send again only if nothing was answered
                if i == 1: sid, r = agent.start(folder, msg, a.model, log, desk)
                else: r = agent.resume(folder, sid, msg, a.model, log, desk, fork=False)
                if r.get("subtype") == "success" and not r.get("is_error"): break
                bad = {"job": i, "attempt": attempt, "end": str(r)[:400]}; steps.append({"job": i, "name": name, "failed": bad}); time.sleep(120 * (attempt + 1))
            else: raise RuntimeError(f"job {i} failed three times: {bad}")
            it = (r.get("usage") or {}).get("iterations") or [{}]; ctx = sum(it[-1].get(k, 0) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens"))
            steps.append({"job": i, "name": name, "seconds": round(time.time() - t), "context_tokens": ctx, "session": r.get("session_id")}); print(run, steps[-1], flush=True)
            shutil.copytree(folder / "out", res / "files" / f"{i:02d}_{name}")
        for q, msg in (("open", OPEN), ("direct", DIRECT), ("spotted", SPOTTED)):
            f = WORK / f"{desk}.{q}.jsonl"; f.unlink(missing_ok=True); agent.resume(folder, sid, msg, a.model, f, desk, fork=True); agent.slim(f, res / f"{q}.jsonl")
        (res / "done.json").write_text(json.dumps({"run": run, "desk": desk, "session": sid, "steps": steps}, indent=1))
    finally:
        agent.slim(log, res / "log.jsonl"); (res / "steps.json").write_text(json.dumps(steps, indent=1)); agent.unbox(desk)


if __name__ == "__main__": main()
