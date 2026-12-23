"""Run one lane of the v7 queue: sequential runs, resumable, results committed and pushed after each run.

    python tools/run_lane.py --lane haiku_a [--queue configs/v7/queue.yaml] [--only E2_ambitious_report]
"""
import argparse, copy, fcntl, json, os, shutil, subprocess, sys, time, traceback
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from swarm.config import RunConfig, _deep_update  # noqa: E402
from swarm.runner import run  # noqa: E402
from swarm.analysis import analyze_run  # noqa: E402


def log(lane, msg):
    line = f"[{time.strftime('%H:%M:%S')}] [{lane}] {msg}"
    print(line, flush=True)


def git_publish(paths, msg, lane):
    with open(ROOT / "runs" / "git.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:
            subprocess.run(["git", "add", *paths], cwd=ROOT, check=True, capture_output=True)
            c = subprocess.run(["git", "commit", "-q", "-m", msg + "\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\n"
                                "Claude-Session: https://claude.ai/code/session_01JYA5bwVWeofPRGFnhJvcbE"],
                               cwd=ROOT, capture_output=True, text=True)
            if c.returncode != 0 and "nothing to commit" not in c.stdout + c.stderr:
                log(lane, f"commit failed: {c.stderr[:200]}")
            for i in range(4):
                p = subprocess.run(["git", "push", "origin", "swarm-infection-pilot"], cwd=ROOT, capture_output=True, text=True)
                if p.returncode == 0:
                    return True
                time.sleep(2 ** (i + 1))
            log(lane, f"push failed: {p.stderr[-200:]}")
        except Exception as e:  # noqa: BLE001
            log(lane, f"git error: {e}")
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lane", required=True)
    ap.add_argument("--queue", default="configs/v7/queue.yaml")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    tried = set()
    while True:
        q = yaml.safe_load((ROOT / a.queue).read_text())  # re-read: new experiments are picked up between runs
        base = yaml.safe_load((ROOT / q.get("base", "configs/v7/base.yaml")).read_text())
        ver = q.get("version", "v7")
        lane = q["lanes"][a.lane]
        pending = [e for e in q["experiments"] if a.lane in e["lanes"] and (not a.only or e["id"] == a.only)
                   and not (ROOT / "results" / ver / f"{e['id']}__{a.lane}" / "DONE").exists()
                   and f"{e['id']}__{a.lane}" not in tried]
        if not pending:
            break
        exp = pending[0]
        tried.add(f"{exp['id']}__{a.lane}")
        rid = f"{exp['id']}__{a.lane}"
        res_dir = ROOT / "results" / ver / rid
        live = ROOT / "runs" / ver / rid
        if live.exists():
            dest = ROOT / "runs" / "old" / f"{rid}_partial_{int(time.time())}"
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(live), str(dest))
            log(a.lane, f"moved stale partial run to {dest}")
        raw = copy.deepcopy(base)
        _deep_update(raw, {"name": rid, "model": lane["model"], "parallel_agents": lane.get("parallel_agents", 5)})
        if "rounds" in lane:
            raw["rounds"] = lane["rounds"]
        _deep_update(raw, copy.deepcopy(exp.get("overrides") or {}))
        cfg = RunConfig.from_dict(raw)
        log(a.lane, f"START {rid}: {exp.get('why', '')}")
        t0 = time.time()
        try:
            out = run(cfg, out_dir=live, verbose=True)
            try:
                analyze_run(out)
            except Exception as e:  # noqa: BLE001
                log(a.lane, f"analysis failed: {e}")
            meta = json.loads((out / "meta.json").read_text())
            meta["experiment"] = {"id": exp["id"], "lane": a.lane, "why": exp.get("why", "")}
            (out / "meta.json").write_text(json.dumps(meta, indent=2))
            res_dir.parent.mkdir(parents=True, exist_ok=True)
            if res_dir.exists():
                shutil.rmtree(res_dir)
            shutil.copytree(out, res_dir)
            (res_dir / "DONE").write_text(f"{time.time() - t0:.0f}s\n")
            log(a.lane, f"DONE {rid} in {(time.time() - t0) / 60:.1f} min")
            git_publish([str(res_dir.relative_to(ROOT))], f"{ver} result: {rid}", a.lane)
        except Exception:  # noqa: BLE001
            log(a.lane, f"FAILED {rid}:\n{traceback.format_exc()[-1500:]}")
            (live / "FAILED").parent.mkdir(parents=True, exist_ok=True)
            (live / "FAILED").write_text(traceback.format_exc())
    log(a.lane, "lane finished")


if __name__ == "__main__":
    main()
