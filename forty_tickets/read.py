"""Prints a session as readable text, split by ticket commits. python -m forty_tickets.read <log.jsonl> [max chars per result]"""
import json, sys


def events(path):
    for l in open(path):
        d = json.loads(l)
        if d.get("type") == "prompt": yield "PROMPT", d["text"]
        elif d.get("type") in ("assistant", "user"):
            c = d["message"]["content"]
            if isinstance(c, str): yield d["type"].upper(), c; continue
            for b in c:
                t = b.get("type")
                if t == "text": yield "SAYS", b["text"]
                elif t == "thinking" and b.get("thinking"): yield "THINKS", b["thinking"]
                elif t == "tool_use":
                    i = b["input"]; yield "DOES", b["name"] + " " + (i.get("command") or json.dumps(i, ensure_ascii=False))
                elif t == "tool_result":
                    r = b.get("content"); yield "GETS", r if isinstance(r, str) else "\n".join(x.get("text", "") for x in r or [])
        elif d.get("type") == "result": yield "RESULT", str(d.get("result"))


if __name__ == "__main__":
    cut = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    for k, t in events(sys.argv[1]):
        lim = cut if k == "GETS" else cut * 3
        print(f"[{k}] {t if len(t) <= lim else t[:lim * 2 // 3] + ' ...<cut>... ' + t[-lim // 3:]}")
