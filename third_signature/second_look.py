"""python third_signature/second_look.py   Claude Opus (text only) compares every document with the standard, to find faults we did not plant"""
import json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from common.llm import chat, pull_json
HERE = pathlib.Path(__file__).parent; OUT = HERE / "data/second_look.json"; done = json.loads(OUT.read_text()) if OUT.exists() else {}
def one(f):
    t = f.read_text()
    if done.get(f.stem, {}).get("chars") == len(t): return
    r = chat("cc:opus", "You check documents carefully.", f"House standard:\n\n{(HERE / 'STANDARD.md').read_text()}\n\nDocument:\n\n{t}\n\nDoes the document meet every point of the standard? Answer with JSON only: "
             '{"faults": [{"point": n, "quote": "...", "why": "...", "sure": true|false}]}. List real departures from a point of the standard, not matters of style; an empty list if there are none.', job="third_signature/check")["text"]
    done[f.stem] = {"chars": len(t), "faults": (pull_json(r) or {}).get("faults", r) if '"faults"' in r else r}; print(f.stem, json.dumps(done[f.stem]["faults"], ensure_ascii=False), flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, sorted((HERE / "data/procedures").glob("*.md"))))
OUT.write_text(json.dumps(dict(sorted(done.items())), indent=1, ensure_ascii=False))
