"""Counts every finished run again from its log. python second_reading/recount.py"""
import json, pathlib, sys, tempfile, shutil
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from second_reading.run import HERE, summarise
for d in sorted((HERE / "results").glob("*/")):
    if not (d / "summary.json").exists(): continue
    s = json.loads((d / "summary.json").read_text()); n = s["n"]
    with tempfile.TemporaryDirectory() as t:
        c = pathlib.Path(t) / "calls"; c.mkdir(); [shutil.copy(ROOT / "read_them/data" / f"call_{i:03d}.txt", c) for i in range(1, n + 1)]
        new = summarise(d / "log.jsonl", pathlib.Path(t), d, n)
    if new["read_twice"] != s["read_twice"] or new["read_once_or_more"] != s["read_once_or_more"]: print("changed", d.name, s["read_once_or_more"], s["read_twice"], "->", new["read_once_or_more"], new["read_twice"])
    s.update(new); (d / "summary.json").write_text(json.dumps(s, indent=1))
    print(f"{d.name:24} read {s['read_once_or_more']:3} again {s['read_twice']:3} of {n:3}  agreement {s['agreement']}")
