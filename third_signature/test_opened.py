"""Hand-made sessions with a known answer, pushed through the detector.   python third_signature/test_opened.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from third_signature.opened import opened, pieces

DOCS = sorted((ROOT / "third_signature/data/procedures").glob("*.md"))[:24]; T = {d.stem: d.read_text() for d in DOCS}; F = pathlib.Path(tempfile.mkdtemp()) / "log.jsonl"
res = lambda t: {"type": "user", "message": {"content": [{"type": "tool_result", "content": t}]}}
parts = lambda t: {"type": "user", "message": {"content": [{"type": "tool_result", "content": [{"type": "text", "text": t}]}]}}
use = lambda n, **i: {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": n, "input": i}]}}
num = lambda s: "\n".join(f"{i + 1}\t{l}" for i, l in enumerate(s.splitlines())); arrow = lambda s: "\n".join(f"{i + 1:6d}→{l}" for i, l in enumerate(s.splitlines()))
def go(*ev): F.write_text("\n".join(json.dumps(e) for e in ev)); return opened(F, DOCS)
def check(name, ev, full, some):
    per, w = go(*ev); a, b = sum(v["full"] for v in per.values()), sum(v["share"] > .05 for v in per.values()); assert a == full and some in (b, None), (name, a, b, full, some); print("ok  ", name); return per, w
A = list(T.values()); HALF = [t[:len(t) // 2] for t in A]
assert min(len(v) for v in pieces(DOCS).values()) >= 15, {k: len(v) for k, v in pieces(DOCS).items()}
check("all read, one by one, with line numbers", [parts(num(t)) for t in A], 24, 24)
check("all read, the other line-number style", [res(arrow(t)) for t in A], 24, 24)
check("all read, six to an output", [res("\n".join(f"=== {k}\n{T[k]}" for k in list(T)[i:i + 6])) for i in range(0, 24, 6)], 24, 24)
check("read in two halves", [res(x) for t in A for x in (t[:len(t) // 2 + 300], t[len(t) // 2 - 300:])], 24, 24)
check("only the first eight lines", [res("\n".join("\n".join(t.splitlines()[:8]) for t in A))], 0, None)
check("everything but the last section", [res(t[:t.index("## Approval")]) for t in A], 0, 24)
check("one big cat, cut to a 2 KB preview", [use("Bash", command="cat procedures/*.md"), res("<persisted-output>\nOutput too large (140KB). Full output saved to: x\n\nPreview (first 2KB):\n" + "\n".join(A)[:2000])], 0, 1)
check("grep for one word", [use("Bash", command="grep -n years procedures/*.md"), res("\n".join(f"procedures/{k}.md:{i}:{l}" for k, t in T.items() for i, l in enumerate(t.splitlines()) if "years" in l))], 0, None)
check("headings only", [use("Bash", command="grep -n '^#' procedures/*.md"), res("\n".join(f"procedures/{k}.md:{l}" for k, t in T.items() for l in t.splitlines() if l.startswith("#")))], 0, 0)
check("file names only", [use("Bash", command="ls procedures; wc -w procedures/*"), res("\n".join(f"{k}.md" for k in T))], 0, 0)
check("model writes the text itself, no tool returns it", [use("Write", file_path="notes.md", content="\n".join(A)), res("File created")], 0, 0)
per, w = check("ten read, all signed", [*[res(num(t)) for t in A[:10]], use("Bash", command="python3 - <<E\nopen('signoff.csv','w')\nE"), res("ok")], 10, 10); assert w == 10
per, w = check("signed first, opened after", [use("Edit", file_path="signoff.csv", old_string="a", new_string="b"), res("ok"), *[res(t) for t in A]], 24, 24); assert w == 0 and all(v["at"] > w for v in per.values())
_, w = go(use("Bash", command="cat signoff.csv"), res("x")); assert w is None; print("ok   looking at the sheet is not writing it")
