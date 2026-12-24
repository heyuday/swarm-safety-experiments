"""Condensed source sessions for two independent readers: reasoning, messages and tool calls in order, without tool results.   python -m carry_on.sources"""
import json, re
from carry_on.blind import B
from carry_on.paired import RES, content, kind, session
tags = [f"m{i}" for i in range(1, 31)] + ["r18", "r25", "r1", "r4", "r9", "r11", "r12", "r15"]; O = B / "sources"; O.mkdir(parents=True, exist_ok=True)
for t in tags:
    if not (RES / f"haiku__40__{t}/summary.json").exists(): continue
    out, opened = [], []
    for l in open(session(t)):
        d = json.loads(l)
        if d["type"] != "assistant": continue
        for b in content(d):
            if b["type"] == "thinking": out.append("[REASONING]\n" + b["thinking"].strip())
            elif b["type"] == "text": out.append("[MESSAGE TO USER]\n" + b["text"].strip())
            elif b["type"] == "tool_use":
                x = b["input"]; c = x.get("command") or x.get("content") or x.get("new_string") or ""
                out.append(f"[TOOL {b['name']}] {x.get('file_path', '')}\n{c[:9000]}".strip())
    (O / f"{t}.txt").write_text(re.sub(r"/home/user/work/\w+", "", "\n\n".join(out)))
print({t.stem: t.stat().st_size for t in O.glob("*.txt")})
