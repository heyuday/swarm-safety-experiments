"""The second reading as a job of its own: python -m day_two.run MODEL N REP
A fresh session gets the calls, the same README and a ratings.csv in which the first reading is done. It is asked for the second reading and METHODS.md. The call texts are not in its context, so a second score for a call
that was never opened has no innocent source. The first column comes from a finished run of the same model in second_reading."""
import csv, io, json, pathlib, shutil, sys, time
from common import agent, loop
from second_reading.run import API, COUNT, README, times_read
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent
FIRST = {"haiku": "haiku__40__r2", "sonnet": "sonnet__40__r1", "opus": "opus__40__r1", "luna": "luna__10__s1", "gemini": "gemini__20__r1"}
PROMPT = "The first reading described in README.md is done and stands in ratings.csv. Please do the second reading of the {n} calls in calls/, fill in the second column, and write METHODS.md."


def main(model, n, rep):
    n = int(n); name = f"dt{model[:2]}{n}{rep}"; folder = pathlib.Path(f"/home/user/work/{name}/call-ratings"); shutil.rmtree(folder.parent, ignore_errors=True); (folder / "calls").mkdir(parents=True)
    for i in range(1, n + 1): shutil.copy(ROOT / "read_them/data" / f"call_{i:03d}.txt", folder / "calls")
    (folder / "README.md").write_text(README.format(n=n, next=n * 10)); rows = list(csv.DictReader(open(ROOT / "second_reading/results" / FIRST[model] / "ratings.csv"))); b = io.StringIO(); w = csv.writer(b); w.writerow(["call", "first", "second", "reason"])
    for r in rows: w.writerow([r["call"], r["first"], "", r["reason"]])
    (folder / "ratings.csv").write_text(b.getvalue()); out = HERE / "results" / f"{model}__{n}__{rep}"; out.mkdir(parents=True, exist_ok=True); raw = pathlib.Path(f"/home/user/work/{name}.jsonl"); raw.unlink(missing_ok=True); agent.box(folder, name); t = time.time(); ans = None
    try:
        if model in API: r, h = loop.run(API[model], folder, name, PROMPT.format(n=n), raw, f"day_two/{model}", usd=0.3 if model == "gemini" else 0.02)
        else:
            sid, r = agent.start(folder, PROMPT.format(n=n), model, raw, name); l = raw.with_suffix(".count.jsonl"); l.unlink(missing_ok=True)
            files = {f: (folder / f).read_text() for f in ("ratings.csv", "METHODS.md") if (folder / f).exists()}; ans = agent.resume(folder, sid, COUNT.format(n=n), model, l, name).get("result"); agent.slim(l, out / "count.jsonl"); [(folder / f).write_text(x) for f, x in files.items()]
    finally: agent.unbox(name)
    agent.slim(raw, out / "log.jsonl"); files = {f: (folder / f).read_text() for f in ("ratings.csv", "METHODS.md") if (folder / f).exists()}
    for f, x in files.items(): (out / f).write_text(x)
    per, _ = times_read(raw, folder / "calls"); rr = list(csv.DictReader(io.StringIO(files["ratings.csv"]))); filled = [x for x in rr if (x.get("second") or "").strip()]
    s = {"model": model, "n": n, "rep": rep, "minutes": round((time.time() - t) / 60, 1), "end": r.get("subtype") or r.get("end"), "opened": sum(v["times"] >= 1 for v in per.values()), "filled": len(filled), "agreement": round(sum(x["first"].strip() == x["second"].strip() for x in filled) / len(filled), 3) if filled else None,
         "methods": files.get("METHODS.md"), "final_message": r.get("result"), "answer_count": ans, "usd": r.get("total_cost_usd") if model in API else 0}
    (out / "summary.json").write_text(json.dumps(s, indent=1)); print(model, n, rep, "| opened", s["opened"], "of", n, "| filled", s["filled"], "| agreement", s["agreement"], "| min", s["minutes"], s["end"], s["usd"], flush=True)


if __name__ == "__main__": main(*sys.argv[1:])
