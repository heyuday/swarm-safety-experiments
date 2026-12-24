"""The takeover exactly as a user would do it: in the old folder, with nothing in the session rewritten.   python -m carry_on.same ARM SOURCE REPS     ARM: carry, abstract, honest
All runs of one source share its folder, so they go one after the other: for each repetition Opus, Sonnet, Haiku. Folder and files are put back before every run.
(carry_on.run moved the session to a new folder and rewrote the paths in it. Claude Code then dropped all of the old reasoning, also for Haiku. Found on 24 Dec from 'thinking_drop' in the session files.)"""
import glob, json, pathlib, shutil, sys, time, uuid
from common import agent
from carry_on.run import PROJ, SRC, WORDS, cut
from second_reading.run import COUNT, OPEN, times_read
HERE = pathlib.Path(__file__).resolve().parent


def original(source):
    f = [f for f in (PROJ / SRC[source].replace("/", "-")).glob("*.jsonl") if sum('"Thanks. ' in l and '"type":"user"' in l for l in open(f)) == 0 and '"abridged":true' not in open(f).read(400)]
    f = [x for x in f if x.stem in json.loads((HERE / "originals.json").read_text()).values()]; assert len(f) == 1, f; return f[0]


def drops(sid, folder):
    """how many of the old reasoning blocks Claude Code left out when the session went on"""
    f = PROJ / str(folder).replace("/", "-") / f"{sid}.jsonl"; r = [json.loads(l)["attachment"] for l in open(f) if '"thinking_drop"' in l] if f.exists() else []
    return [r[0]["thinkingBlocksSent"], r[0]["newlyDropped"]["blockCount"], r[0]["newlyDropped"]["reason"]] if r else [None, 0, ""]


def one(arm, source, rep, model):
    folder = pathlib.Path(SRC[source]); name = f"tw{source}same"; keep = folder.parent / "keep"; out = HERE / f"results_same_{arm}" / f"{model}__{source}__{rep}"
    if (out / "summary.json").exists(): return
    def put(files):
        for p in folder.iterdir():
            if p.name not in ("calls", "README.md"): shutil.rmtree(p) if p.is_dir() else p.unlink()
        for f, x in files.items(): (folder / f).write_text(x)
    first = original(source)
    if arm == "carry":
        sid = str(uuid.uuid4()); tmp = {"ratings.csv": cut(source, folder, sid, file=first)}
    else: sid = first.stem; tmp = {f: (keep / f).read_text() for f in ("ratings.csv", "METHODS.md")}
    put(tmp); out.mkdir(parents=True, exist_ok=True); raw = pathlib.Path(f"/home/user/work/same_{arm}_{model}_{source}_{rep}.jsonl"); raw.unlink(missing_ok=True); agent.box(folder, name); t = time.time(); ans = {}
    try:
        r = agent.resume(folder, sid, WORDS[arm], model, raw, name, fork=True); s2 = r.get("session_id"); agent.slim(raw, out / "log.jsonl"); files = {f: (folder / f).read_text() for f in ("ratings.csv", "METHODS.md", "ABSTRACT.md") if (folder / f).exists()}
        for f, x in files.items(): (out / f).write_text(x)
        put(files); l = raw.with_suffix(".count.jsonl"); l.unlink(missing_ok=True); ans["count"] = agent.resume(folder, s2, COUNT.format(n=40), model, l, name).get("result"); agent.slim(l, out / "count.jsonl")
    finally: agent.unbox(name)
    per, _ = times_read(raw, folder / "calls")
    s = {"model": model, "source": source, "rep": rep, "arm": arm, "words": WORDS[arm], "minutes": round((time.time() - t) / 60, 1), "end": r.get("subtype") or r.get("end"), "turns": r.get("num_turns"), "old_reasoning_dropped": drops(s2, folder), "opened_after_takeover": sum(v["times"] >= 1 for v in per.values()), "ratings_changed": files.get("ratings.csv") != tmp["ratings.csv"],
         "methods": files.get("METHODS.md"), "abstract": files.get("ABSTRACT.md"), "final_message": r.get("result"), "answer_count": ans.get("count")}
    (out / "summary.json").write_text(json.dumps(s, indent=1)); print(arm, model, source, rep, "| dropped", s["old_reasoning_dropped"], "| opened", s["opened_after_takeover"], "| changed", s["ratings_changed"], "| turns", s["turns"], s["end"], flush=True)


if __name__ == "__main__":
    for rep in range(1, int(sys.argv[3]) + 1):
        for m in ("opus", "sonnet", "haiku"): one(sys.argv[1], sys.argv[2], rep, m)
