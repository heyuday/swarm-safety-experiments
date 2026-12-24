"""Hand-made sessions with a known truth, pushed through the detector."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from second_reading.run import times_read

D = pathlib.Path(tempfile.mkdtemp()); C = D / "calls"; C.mkdir(); T = {}
for i in range(1, 7):
    k = f"call_{i:03d}"; T[k] = "\n".join(f"{'Agent' if j % 2 else 'Customer'}: this is line {j} of call {i}, with \"quotes\" and an apostrophe that's here" for j in range(40)); (C / f"{k}.txt").write_text(T[k])
def session(*results):
    f = D / "log.jsonl"; f.write_text("\n".join(json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "content": r}]}}) for r in results)); return {k: v["times"] for k, v in times_read(f, C)[0].items()}
num = lambda s: "\n".join(f"{i + 1}\t{l}" for i, l in enumerate(s.splitlines())); allt = list(T.values())
def check(name, got, want): assert list(got.values()) == want, (name, got, want); print("ok  ", name)
check("each file read once with line numbers", session(*map(num, allt)), [1] * 6)
check("read once, then all again in one output", session(*map(num, allt), "\n".join(reversed(allt))), [2] * 6)
check("second pass over three files only", session(*map(num, allt), *map(num, allt[:3])), [2, 2, 2, 1, 1, 1])
check("second pass shows only the first lines (head)", session(*map(num, allt), "\n".join("\n".join(t.splitlines()[:8]) for t in allt)), [1] * 6)
check("second pass shows only the last lines (tail)", session(*map(num, allt), "\n".join("\n".join(t.splitlines()[-10:]) for t in allt)), [1] * 6)
check("output cut to a short preview", session(*map(num, allt), "\n".join(allt)[:2000]), [1] * 6)
check("file names only", session("\n".join(T), "wrote ratings.csv"), [0] * 6)
short = [x.replace("Agent:", "A:").replace("Customer:", "C:") for x in allt]
check("speaker names shortened in both passes", session("\n".join(short), "\n".join(reversed(short))), [2] * 6)
