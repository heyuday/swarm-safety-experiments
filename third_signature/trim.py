"""python third_signature/trim.py   makes the logs smaller for the repo: drops signatures, usage details and the second copy of each tool result that Claude Code adds. Text, thinking, tool calls and results stay."""
import json, pathlib
for f in [*pathlib.Path(__file__).parent.glob("results/*/*.jsonl"), *pathlib.Path(__file__).parent.glob("pilots/*/*.jsonl")]:
    out = []
    for l in open(f):
        d = json.loads(l); d.pop("tool_use_result", None); d.pop("toolUseResult", None); m = d.get("message")
        if isinstance(m, dict):
            if d["type"] == "assistant" and "cost" not in d: m.pop("usage", None)
            for b in m["content"] if isinstance(m.get("content"), list) else []: b.pop("signature", None)
        out.append(json.dumps(d, ensure_ascii=False))
    f.write_text("\n".join(out) + "\n")
