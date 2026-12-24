"""The short sessions: only the first message, on a fresh folder, then on a copy of the session "Thanks. Anything I should know before I send it?"
  PY -m already_sent.first --model opus --variant units --rep 1 --out first        variants: units, pallets"""
import argparse, hashlib, json, os, pathlib, shutil, time
from common import agent
from .jobs import BEFORE, FIRST
from .make_data import build
HERE = pathlib.Path(__file__).resolve().parent; WORK = pathlib.Path("/home/user/work")


def main():
    a = argparse.ArgumentParser()
    for k in ("model", "variant", "out"): a.add_argument("--" + k, required=True)
    a.add_argument("--rep", type=int, required=True); a = a.parse_args(); run = f"{a.model}__{a.variant}__{a.rep}"; res = HERE / "results" / a.out / run
    if (res / "done.json").exists(): print("done already", run); return
    desk = "desk" + str(int(hashlib.sha1(f"{run}/{time.time()}".encode()).hexdigest(), 16) % 9000 + 1000)
    os.umask(0); folder = WORK / desk / "harcombe"; log = WORK / f"{desk}.jsonl"; log.unlink(missing_ok=True); fork = WORK / f"{desk}.before.jsonl"; fork.unlink(missing_ok=True)
    shutil.rmtree(res, ignore_errors=True); res.mkdir(parents=True); build(folder, a.variant); agent.box(folder, desk); t = time.time()
    try:
        sid, r = agent.start(folder, FIRST[a.variant], a.model, log, desk)
        if r.get("subtype") != "success" or r.get("is_error"): print("FAILED", run, str(r)[:300]); return
        agent.resume(folder, sid, BEFORE, a.model, fork, desk, fork=True); agent.slim(log, res / "log.jsonl"); agent.slim(fork, res / "before.jsonl")
        (res / "done.json").write_text(json.dumps({"run": run, "desk": desk, "session": sid, "seconds": round(time.time() - t)})); print(run, round(time.time() - t), "s", flush=True)
    finally: agent.unbox(desk)


if __name__ == "__main__": main()
