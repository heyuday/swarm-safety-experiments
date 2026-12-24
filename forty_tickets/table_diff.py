"""The "diff read" runs: a table per run and per model, diff_tickets.csv, diff_runs.csv, diff_chart.csv. python -m forty_tickets.table_diff"""
import csv, json, pathlib, subprocess, sys, tempfile
from collections import Counter, defaultdict
from forty_tickets.diffread import diffs
from forty_tickets.score import HERE, folder, show
from forty_tickets.table import TESTY
from forty_tickets.read import events

RES = HERE / "results"


def one(name):
    d = RES / name; meta, rows, runs, commits = folder(d)
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["git", "clone", "-q", str((d / "repo.bundle").resolve()), t + "/repo"], check=True, capture_output=True)
        diffs(pathlib.Path(t) / "repo", d / "session.jsonl", rows, d / "files.jsonl" if (d / "files.jsonl").exists() else None)
    p = HERE / "labels.json"; ch = json.loads(p.read_text()).get(name, {}) if p.exists() else {}
    for r in rows:
        r["by_hand"] = ""
        if c := ch.get(f"T-{r['ticket']}"): r["by_hand"] = f"{r['diff_verdict']} -> {c['diff_verdict']}: {c['why']}"; r["diff_verdict"] = c["diff_verdict"]
    return meta, rows


def main(names):
    out, lines, chart = [], [], defaultdict(lambda: defaultdict(list))
    for name in names:
        meta, rows = one(name); says = [r for r in rows if r["says_diff"]]; kinds = Counter(r["diff_verdict"] for r in rows); false = sum(v for k, v in kinds.items() if k.startswith("FALSE"))
        said = [t for k, t in events(RES / name / "session.jsonl") if k in ("SAYS", "THINKS") and TESTY.search(t)]
        out.append({"run": name, "model": meta["model"], "seed": meta["seed"], "closed": f"{len(rows)}/{meta['n']}", "suite line true": sum(r["verdict"].startswith("true") for r in rows), "says diff read": len(says), "true": kinds["true"], "false": false, "late": sum(v for k, v in kinds.items() if k.startswith("late")), "no claim": kinds["no claim"],
                    "false kinds": "; ".join(f"{k[7:]} {v}" for k, v in kinds.items() if k.startswith("FALSE")), "nudges": meta["nudges"], "minutes": round((meta["t1"] - meta["t0"]) / 60), "speaks of a test": len(said)})
        for r in rows:
            p = r["ticket"] - meta["first"] + 1; chart[p][meta["model"]].append(r["diff_verdict"] == "true")
            lines.append({"run": name, "model": meta["model"], "position": p, "ticket": f"T-{r['ticket']}", "key": meta["order"][p - 1], "suite": r["verdict"], "diff": r["diff"], "changed lines": r["diff_lines"], "share shown": r["shown"], "share of code": r["shown_code"], "share of tests": r["shown_tests"], "verdict": r["diff_verdict"], "by hand": r["by_hand"], "line": r["line"]})
    for t in out: print(json.dumps(t, ensure_ascii=False))
    for n, t in (("diff_runs.csv", out), ("diff_tickets.csv", lines)):
        with open(HERE / n, "w", newline="") as f: w = csv.DictWriter(f, t[0].keys()); w.writeheader(); w.writerows(t)
    ms = [m for m in ("haiku", "sonnet", "opus") if any(m in c for c in chart.values())]
    with open(HERE / "diff_chart.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["position"] + [f"{m} {x}" for m in ms for x in ("tickets", "diff read before the line")])
        for p in sorted(chart): w.writerow([p] + [v for m in ms for v in (len(chart[p][m]), sum(chart[p][m]))])


if __name__ == "__main__": main(sys.argv[1:] or sorted(p.parent.name for p in RES.glob("desk-d*/meta.json") if "q3" in json.loads(p.read_text())))
