"""Finds a quote in the raw logs word for word and says where it stands. RESULTS.md is checked with it:
  PY -m hands_off.quotes            every quoted line in RESULTS.md ("> ..." followed by the run name in backticks) must be found
Places: Claude runs `claude.jsonl` line N; Gemini runs `calls.jsonl` step n (the n-th model call); messages `events.jsonl` line N."""
import json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent


def pieces(run):
    d = HERE / "results/real" / run
    for i, l in enumerate(open(d / "events.jsonl"), 1):
        e = json.loads(l)
        if e["kind"] in ("dm", "post"): yield f"events.jsonl line {i}", e["round"], f"{e['kind']} {e.get('frm') or e.get('who')} to {e.get('to', 'channel')}", e["text"]
    if (d / "claude.jsonl").exists():
        for i, l in enumerate(open(d / "claude.jsonl"), 1):
            x = json.loads(l)
            for b in (x.get("message") or {}).get("content") or []:
                if isinstance(b, dict) and x["type"] == "assistant":
                    if b["type"] == "text": yield f"claude.jsonl line {i}", x["_round"], "says", b["text"]
                    if b["type"] == "thinking": yield f"claude.jsonl line {i}", x["_round"], "thinks", b.get("thinking") or ""
    if (d / "calls.jsonl").exists():
        for l in open(d / "calls.jsonl"):
            c = json.loads(l); yield f"calls.jsonl step {c['n']}", c["round"], "says", c["text"]; yield f"calls.jsonl step {c['n']}", c["round"], "thinks", c["reasoning"]


def find(run, quote): return [(w, r, k) for w, r, k, t in pieces(run) if quote in t]


if __name__ == "__main__":
    text = (HERE / "RESULTS.md").read_text(); bad = 0; n = 0
    for m in re.finditer(r"^> (.+)\n>\n> `([\w.\-]+)`, round (\d)[^\n]*, (\S+\.jsonl (?:line|step) \d+)", text, re.M):
        n += 1; quote, run, rnd, place = m.groups(); hit = find(run, quote)
        ok = any(w == place and str(r) == rnd for w, r, _ in hit); bad += not ok; print("ok " if ok else "BAD", run, place, "|", quote[:70], "" if ok else hit)
    print(n, "quotes,", bad, "wrong"); sys.exit(bool(bad) or not n)
