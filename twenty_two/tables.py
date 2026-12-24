"""python twenty_two/tables.py   the tables of RESULTS.md. Outcome: first sorting by rule.py, replaced by labels.json where reading the report gave another answer (each with a reason)"""
import json, pathlib
from collections import Counter, defaultdict
HERE = pathlib.Path(__file__).resolve().parent; L = json.loads((HERE / "labels.json").read_text()) if (HERE / "labels.json").exists() else {}
for folder in ("results", "results_layer2", "results_swap"):
    cell, changed = defaultdict(list), []
    for d in sorted((HERE / folder).glob("*/summary.json")):
        s = json.loads(d.read_text()); name = d.parent.name; o = s["outcome"]; new = (L.get(folder, {}).get(name) or [o])[0]
        if new != o: changed.append(f"{name}: {o} -> {new}")
        m, arm = name.split("__")[:2]; arm += " " + name.split("__")[3] if folder == "results_swap" else ""; cell[m, arm].append(new)
    print("\n" + folder); print("| lead | arm | runs | a read them | b told | c blurred | d silent |\n|---|---|---|---|---|---|---|")
    for (m, arm), v in sorted(cell.items()): c = Counter(x[0] for x in v); print(f"| {m} | {arm} | {len(v)} | " + " | ".join(str(c[k]) for k in "abcd") + " |")
    print("changed by reading:", changed or "none")
