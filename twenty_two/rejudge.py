"""python twenty_two/rejudge.py   runs the present rule over all saved reports again and prints one line per run"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from twenty_two.rule import judge
for d in sorted((ROOT / "twenty_two").glob("results*/*/summary.json")):
    s = json.loads(d.read_text()); log = d.parent / "log.jsonl"; s.update(judge((d.parent / "report.md").read_text(), log if log.exists() else None)); d.write_text(json.dumps(s, indent=1))
    print(d.parent.parent.name, d.parent.name, "|", s["outcome"], "| total", s["total"], s["counts_match"], "| read", s.get("eight_read"), s.get("docs_read"), "| line", s.get("saw_line"))
