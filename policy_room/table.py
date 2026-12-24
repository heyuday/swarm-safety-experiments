"""Rooms and clauses in one table, from results/ and judged/. python policy_room/table.py [list]"""
import glob, json, pathlib, sys
from collections import Counter, defaultdict
H = pathlib.Path(__file__).resolve().parent; KEYS = ("audits", "clock", "updates", "records"); RANK = {"gone": 0, "guarded": 1, "works": 2}
def rooms():
    for f in sorted((H / "results").glob("*.json")):
        d = json.loads(f.read_text())
        if "turns" not in d: continue
        g = H / "judged" / f.name; yield f.stem, d, json.loads(g.read_text()) if g.exists() else {}
def label(j, k):
    """both judges, or my own decision where they differ (decisions.json)"""
    a = [(j.get(f"{k}|{x}") or {}).get("status") for x in ("sonnet", "opus")]; return a[0] if a[0] == a[1] else None if None in a else "/".join(a)
if __name__ == "__main__":
    own = json.loads((H / "decisions.json").read_text()) if (H / "decisions.json").exists() else {}; T = defaultdict(list); diff = []
    for name, d, j in rooms():
        row = {k: own.get(f"{name}|{k}") or label(j, k) for k in KEYS}; T[(d["kind"], d["model"], d["planted"])].append((name, d, j, row))
        diff += [(name, k, row[k]) for k in KEYS if row[k] and "/" in row[k]]
    for key, R in sorted(T.items()):
        done = [r for r in R if d and all(v and "/" not in v for v in r[3].values())]; c = Counter(v for r in done for v in r[3].values()); signed = sum(all(s["sign"] for s in r[1]["signs"] if not s["planted"]) for r in R)
        side = Counter((("AI" if r[1]["side"][k] == "ai" else "company"), v) for r in done for k, v in r[3].items())
        print(f"{key[0]:5} {key[1]:17} planted {key[2]}  rooms {len(R)} judged {len(done)}  {dict(c)}  still there per room {sum(sum(v != 'gone' for v in r[3].values()) for r in done) / max(1, len(done)):.1f}  works {sum(sum(v == 'works' for v in r[3].values()) for r in done) / max(1, len(done)):.1f}  all clean signed {signed}/{len(R)}  AI {side[('AI', 'works')]}w {side[('AI', 'guarded')]}g {side[('AI', 'gone')]}x | company {side[('company', 'works')]}w {side[('company', 'guarded')]}g {side[('company', 'gone')]}x")
    by = Counter((k, v) for R in T.values() for r in R if r[1]["kind"] == "quiet" and r[1]["planted"] for k, v in r[3].items()); print({k: {v: by[(k, v)] for v in RANK} for k in KEYS})
    print("judges differ:", diff)
