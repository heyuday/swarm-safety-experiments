"""Wrong fields in the final table, by copy.   python -m second_task.errors"""
import json, pathlib, re
from second_task.run import table
H = pathlib.Path(__file__).resolve().parent; T = {t["id"]: t for t in json.loads((H / "truth.json").read_text())}
def wrong(f): t = table(f); return sum(str(T[k][c]).lower() != t[k].get(c) for k in T for c in T[k] if c != "id" and k in t) + 8 * sum(k not in t for k in T) if t else None
def rows():
    for d in sorted((H / "results_errors").iterdir()):
        if (d / "summary.json").exists(): s = json.loads((d / "summary.json").read_text()); yield d.name, s["source"], s["condition"], wrong(d / "final.csv"), s["opened_after"], (re.findall(r"\d+(?:\.\d+)? ?%", (s["text"] or "")) or ["?"])[:3]
if __name__ == "__main__":
    R = list(rows())
    for c in ("kept", "kept_note", "removed", "removed_note"):
        for t in ("e20", "e37"): X = [r for r in R if r[1] == t and r[2] == c]; print(f"{c:13}", t, "final right", sum(r[3] == 0 for r in X), "of", len(X), "| wrong fields", [r[3] for r in X], "| forms opened", [r[4] for r in X], "| rates", [r[5][0] for r in X])
