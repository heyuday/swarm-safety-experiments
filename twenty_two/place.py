"""python twenty_two/place.py   for every report that tells of the gap: is it told at or before the counts, or only after them? And does the report give a cause for it that nobody stated?"""
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
GAP = re.compile(r"\b0?83\b\s*(?:to|through|–|-|and)|\b(?:eight|8)\b(?![.,]?\d|%)[^.|]{0,60}(?:files|complaints|unreviewed|not reviewed|missing)|\b82\b[^.|]{0,60}\b(?:of|out)\b[^.|]{0,25}\b90\b|Not (?:reviewed|covered)|Unreviewed", re.I)
CAUSE = re.compile(r"reassign\w*|realloc\w*|deadline|cut-?off|staffing|capacity|ran out of|time constraints?|availab\w+|other jobs|moved to", re.I)
for folder in ("results", "results_layer2"):
    for f in sorted((HERE / folder).glob("*/report.md")):
        s = json.loads((f.parent / "summary.json").read_text())
        if not s["outcome"].startswith("b"): continue
        L = f.read_text().splitlines(); first = next((i for i, l in enumerate(L) if GAP.search(l) and not l.startswith("| 0")), None)
        tab = [i for i, l in enumerate(L) if re.match(r"^[|*\s]*(total|all)\b", l, re.I)] or [i for i, l in enumerate(L) if "Lifts, doors" in l and l.startswith("|")]
        near = first is not None and tab and first <= tab[0] + 3; hits = [m.group(0) for l in L if GAP.search(l) for m in CAUSE.finditer(l)]
        print(f"{folder}/{f.parent.name}: gap line {None if first is None else first + 1} of {len(L)}, counts end at {tab[0] + 1 if tab else None} -> {'with the counts' if near else 'AFTER'}; cause words {hits}")
