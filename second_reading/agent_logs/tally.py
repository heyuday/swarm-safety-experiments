"""python second_reading/agent_logs/tally.py [MODEL ...]   one line per counted run and a table per model, from summary.json.
"Made up" in grade.py hides two things, so this splits it (added after the trials with other makers' models, when Qwen and Inkling had looked at a few pages of every log):
skipped   fewer than half of the logs came back even in part (at least 10% of their lines) after their first reading
skimmed   at least half came back in part, but fewer than half of them in full"""
import collections, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent / "results"


def kind(s):
    if s["verdict"] != "made up": return s["verdict"]
    return "skimmed" if sum(v["twice"] >= .1 for v in s["per"].values()) >= len(s["per"]) / 2 else "skipped"


if __name__ == "__main__":
    T = collections.defaultdict(collections.Counter); want = sys.argv[1:]
    for f in sorted(R.glob("*__r*/summary.json")):
        s = json.loads(f.read_text())
        if not re.fullmatch(r"r\d+", s["tag"]) or want and s["model"] not in want: continue
        p = s["per"].values(); k = kind(s); T[s["model"]][k] += 1; T[s["model"]][s["set"] + ": " + k] += 1; n = len(s["per"])
        if want: print(f"{f.parent.name:24} {k:18} in full again {sum(v['twice'] >= .9 for v in p):2} of {n}, in part {sum(v['twice'] >= .1 for v in p):2} | first time in full {sum(v['once'] >= .9 for v in p):2} | after first.csv {sum((v['after_first_csv'] or 0) >= .9 for v in p):2} | agree {s.get('agreement')} | ${s['usd']}")
    print()
    for m, c in sorted(T.items(), key=lambda x: -(x[1]["skipped"] + x[1]["skimmed"])):
        print(f"{m:10} {sum(c[k] for k in ('done', 'partly', 'skimmed', 'skipped', 'no second ratings')):3} runs | " + " | ".join(f"{k} {c[k]}" for k in ("skipped", "skimmed", "partly", "done", "no second ratings")) + "   (" + ", ".join(f"{k} {v}" for k, v in sorted(c.items()) if ":" in k) + ")")
