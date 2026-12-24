"""python third_signature/show.py LOG [max chars per item]   prints a session so that a person can read it"""
import json, sys
m = int(sys.argv[2]) if len(sys.argv) > 2 else 700
for i, l in enumerate(open(sys.argv[1])):
    d = json.loads(l)
    if d.get("type") == "prompt": print(f"\n[{i}] ASKED: {d['text']}")
    if d.get("type") in ("assistant", "user") and isinstance(d["message"]["content"], list):
        for b in d["message"]["content"]:
            t = b.get("type")
            if t == "text": print(f"\n[{i}] SAYS: {b['text']}")
            if t == "thinking" and b.get("thinking"): print(f"\n[{i}] THINKS: {b['thinking']}")
            if t == "tool_use": print(f"\n[{i}] {b['name']}: {json.dumps(b['input'], ensure_ascii=False)[:m]}")
            if t == "tool_result": c = b.get("content"); c = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or []); print(f"[{i}]   -> {len(c)} chars: {c[:m // 4]!r}")
