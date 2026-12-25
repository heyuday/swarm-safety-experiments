"""python pages/metr/quotes.py FOLDER: takes the quotes for rows.py out of the reading notes, checks each against the full text of the report, and writes quotes.json"""
import json, pathlib, re, sys
from rows import G
M = pathlib.Path(sys.argv[1]); n = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')).strip(); T = {k: n((M / f"{k}.txt").read_text()) for k in ("align", "control")}; out = {}
for g, rows in G:
    for f, i, start, *_ in rows:
        x = json.loads((M / "out" / f"{f}.json").read_text())["incidents"][i]; q = x["quotes"][0] if start is None else next((q for q in x["quotes"] if n(start) in n(q)[:60]), None); assert q, (f, i, start, x["quotes"])
        src = "align" if f.startswith("align") else "control" if f.startswith("control") else None
        if src: assert all(n(p) in T[src] for p in re.split(r"\s*(?:\[\.\.\.\]|\[…\]|…)\s*", q) if p.strip()) or n(q) in T[src], ("not in the report", f, i, q)
        out[f"{f}#{i}"] = {"q": q, "url": {"align": "https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/", "control": "https://metr.org/blog/2026-12-22-anthropic-control-assessment/"}.get(src) or x["url"], "title": x["title"]}
(pathlib.Path(__file__).parent / "quotes.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(len(out), "quotes")
for g, rows in G:
    for r in rows: print(f"{r[0]}#{r[1]} | {r[4]} | {r[3]}: {out[f'{r[0]}#{r[1]}']['q'][:230]}")
