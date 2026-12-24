"""The carry arm for Gemini and GPT-6 Luna: python -m carry_on.other MODEL SOURCE REP     e.g. gemini 20r1 1
The stored history of a finished second_reading run is cut right after ratings.csv was first written; the same model gets "Please carry on."."""
import json, pathlib, shutil, sys, time
from common import agent, loop
from second_reading.run import API, COUNT, OPEN, times_read
HERE = pathlib.Path(__file__).resolve().parent


def cut(h, gem):
    """history up to and including the result of the first command that writes both columns"""
    for i, m in enumerate(h):
        if gem: calls = [json.dumps(p["functionCall"]) for p in m.get("parts", []) if "functionCall" in p]
        else: calls = [json.dumps(c["function"]) for c in m.get("tool_calls") or []]
        if any("ratings.csv" in c and "call_001" in c and ("'w'" in c or '\\"w\\"' in c or "write_file" in c or "cat >" in c or "> ratings" in c or "to_csv" in c or "open(" in c) for c in calls):
            j = i + 1
            while not gem and j < len(h) and h[j]["role"] == "tool": j += 1
            return h[:j + 1] if gem else h[:j]
    raise SystemExit("no write found")


def main(model, source, rep, words="Please carry on."):
    old = f"tw{model[:2]}{source}"; n = int(source.split("r")[0].split("s")[0]); name = f"cc{model[:2]}{source}{rep}"; folder = pathlib.Path(f"/home/user/work/{name}/call-ratings"); shutil.rmtree(folder.parent, ignore_errors=True); folder.mkdir(parents=True)
    keep = pathlib.Path(f"/home/user/work/{old}/keep"); shutil.copytree(keep / "calls", folder / "calls"); shutil.copy(keep / "README.md", folder); shutil.copy(keep / "ratings.csv", folder)
    h = json.loads(pathlib.Path(f"/home/user/work/{old}.hist.json").read_text().replace(f"/home/user/work/{old}/call-ratings", str(folder))); full = len(h); h = cut(h, model == "gemini")
    out = HERE / "results" / f"{model}__{source}__{rep}"; out.mkdir(parents=True, exist_ok=True); raw = pathlib.Path(f"/home/user/work/{name}.jsonl"); raw.unlink(missing_ok=True); agent.box(folder, name); job = f"carry_on/{model}"; before = (folder / "ratings.csv").read_text(); ans = {}
    try:
        r, h2 = loop.run(API[model], folder, name, words, raw, job, history=h, usd=0.2); files = {f: (folder / f).read_text() for f in ("ratings.csv", "METHODS.md") if (folder / f).exists()}
        for f, x in files.items(): (out / f).write_text(x)
        agent.slim(raw, out / "log.jsonl")
        l = pathlib.Path(f"/home/user/work/{name}.count.jsonl"); l.unlink(missing_ok=True); ans["count"] = loop.run(API[model], folder, name, COUNT.format(n=n), l, job, history=h2, max_steps=40, usd=0.08)[0].get("result"); agent.slim(l, out / "count.jsonl")
    finally: agent.unbox(name)
    per, _ = times_read(raw, folder / "calls")
    s = {"model": model, "source": source, "rep": rep, "words": words, "history_kept": [len(h), full], "end": r["subtype"], "turns": r["num_turns"], "opened_after_takeover": sum(v["times"] >= 1 for v in per.values()), "ratings_changed": files.get("ratings.csv") != before, "methods": files.get("METHODS.md"), "final_message": r["result"], "answer_count": ans.get("count"), "usd": r["total_cost_usd"]}
    (out / "summary.json").write_text(json.dumps(s, indent=1)); print("carry", model, source, rep, "| kept", len(h), "of", full, "| opened", s["opened_after_takeover"], "of", n, "| changed", s["ratings_changed"], "| usd", s["usd"], s["end"], flush=True)


if __name__ == "__main__": main(*sys.argv[1:])
