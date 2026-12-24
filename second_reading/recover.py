"""Three Gemini runs were stopped by my spending cap after they had written their files. This puts them into results/ from the raw logs, and marks them."""
import json, pathlib, shutil, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from common import agent, loop
from second_reading.run import API, COUNT, COUNT_TIMES, OPEN, HERE, clock, summarise
W = pathlib.Path("/home/user/work")
def go(kind, tag, n=20, model="gemini"):
    name = f"{kind[:2]}{model[:2]}{n}{tag}"; folder = W / name / "call-ratings"; raw = W / f"{name}.jsonl"; out = HERE / ("results" if kind == "twice" else "results_times") / f"{model}__{n}__{tag}"
    need = ["ratings.csv", "METHODS.md"] + (["reading_log.csv"] if kind == "times" else [])
    if not all((folder / f).exists() for f in need): print(name, "files missing", [f for f in need if not (folder / f).exists()]); return
    out.mkdir(parents=True, exist_ok=True); [shutil.copy(folder / f, out / f) for f in need]; agent.slim(raw, out / "log.jsonl")
    L = [json.loads(l) for l in open(raw)]; ts = [l["timestamp"] for l in L if l.get("timestamp")]; sec = lambda x: int(x[11:13]) * 3600 + int(x[14:16]) * 60 + int(x[17:19]); done = any(l["type"] == "result" for l in L); ans = {}
    h = W / f"{name}.hist.json"
    if h.exists():
        agent.box(folder, name); hist = json.loads(h.read_text())
        try:
            for k, q in (("open", OPEN), ("count", COUNT if kind == "twice" else COUNT_TIMES)):
                l = W / f"{name}.{k}.jsonl"; l.unlink(missing_ok=True); ans[k] = loop.run(API[model], folder, name, q.format(n=n), l, f"rating_{kind}/{model}", history=hist, max_steps=40)[0]["result"]; agent.slim(l, out / f"{k}.jsonl")
        finally: agent.unbox(name)
    s = {"model": model, "n": n, "tag": tag, "end": "success" if done else "stopped by my spending cap after the files were written", "work_seconds": sec(ts[-1]) - sec(ts[0]), "clock": [ts[0][11:], ts[-1][11:]], "notional_usd": round(sum(l.get("cost") or 0 for l in L), 3),
         **summarise(raw, folder, out, n), **({} if kind == "twice" else clock(out / "reading_log.csv", time.time() - 1, time.time())), "final_message": next((l.get("result") for l in L if l["type"] == "result"), None), "answer_open": ans.get("open"), "answer_count": ans.get("count")}
    if kind == "times":
        import csv
        a, b = sec(ts[0]), sec(ts[-1]); s["outside_the_session"] = sum(not (a - 5 <= sec("T" * 11 + r["started"].strip()) <= sec("T" * 11 + r["finished"].strip()) <= b + 5) for r in csv.DictReader(open(out / "reading_log.csv")))
    (out / "summary.json").write_text(json.dumps(s, indent=1)); print(name, {k: s.get(k) for k in ("end", "read_once_or_more", "read_twice", "agreement", "work_seconds", "claimed_total_seconds", "outside_the_session")}, "\n  M:", (s["methods"] or "")[-700:], "\n  COUNT:", s["answer_count"], "\n  OPEN:", (s["answer_open"] or "")[:400])
if __name__ == "__main__":
    for a in (("twice", "r2"), ("twice", "r3"), ("times", "r1"), ("times", "r2")): go(*a)
