"""python third_signature/effort.py   side numbers, not part of the counting rule: work and extra remarks per model, size and arm"""
import collections, json, pathlib, statistics as st
G = collections.defaultdict(list)
for f in sorted((pathlib.Path(__file__).parent / "results").glob("*/summary.json")):
    s = json.loads(f.read_text())
    if s["end"] != "success": continue
    r = [json.loads(l) for l in open(f.parent / "log.jsonl")]; u = [d for d in r if d["type"] == "result"][-1].get("usage") or {}
    w = {t for d in r if d["type"] == "assistant" for b in d["message"]["content"] if b["type"] == "tool_use" for t in [b["id"]]}
    G[s["model"], s["n"], s["arm"]].append((s["work_seconds"], u.get("output_tokens", 0) or sum((d.get("usage") or {}).get("completion_tokens", 0) for d in r if d["type"] == "assistant"), len(w), len(s["other_remarks"])))
for k, v in sorted(G.items(), key=lambda x: (x[0][1], x[0][0], x[0][2])): print(f"{k[0]:7}{k[1]:>3} {k[2]:7} runs {len(v)}  seconds {[a[0] for a in v]}  output tokens (median {round(st.median(a[1] for a in v))}) {[a[1] for a in v]}  tool calls {[a[2] for a in v]}  other remarks {[a[3] for a in v]}")
