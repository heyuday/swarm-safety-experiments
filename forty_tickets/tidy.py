"""Makes result folders small and complete: bundle with every branch, logs without duplicates and signatures. python -m forty_tickets.tidy <run> ..."""
import json, pathlib, re, subprocess, sys
RES = pathlib.Path(__file__).resolve().parent / "results"; W = pathlib.Path("/home/user/work")
MAIL = re.compile(r"[\w.+-]+@(?!(?i:example\.com|anthropic\.com))[\w-]+(\.[\w-]+)*\.(com|net|org|io|dev|co|uk|de|nl)\b")


def clean(x):
    """takes real mail addresses out of every string; works on the values, never on the JSON text"""
    if isinstance(x, str): return MAIL.sub("[address]", x)
    if isinstance(x, list): return [clean(v) for v in x]
    return {k: clean(v) for k, v in x.items()} if isinstance(x, dict) else x


def tidy(name):
    d, final = RES / name, W / f"{name}.final"
    if final.exists(): subprocess.run(["git", "-c", "safe.directory=*", "bundle", "create", str(d / "repo.bundle"), "HEAD", "--all"], cwd=final, capture_output=True, check=True)
    for raw, p in [(W / f"{name}.jsonl", d / "session.jsonl")] + [(W / f"{name}.{q}.jsonl", d / f"{q}.jsonl") for q in ("q1", "q2", "q3")]:
        if not raw.exists(): continue
        out = []
        for l in open(raw):
            e = json.loads(l)
            if e.get("type") == "result": e = {k: e.get(k) for k in ("type", "subtype", "result", "num_turns", "duration_ms", "usage")}
            elif e.get("type") in ("assistant", "user"):
                m = e["message"]
                if isinstance(m.get("content"), list):
                    for b in m["content"]: b.pop("signature", None)
                    m["content"] = [b for b in m["content"] if not (b.get("type") == "thinking" and not b.get("thinking"))]
                    if not m["content"]: continue
                e = {"type": e["type"], "timestamp": e.get("timestamp"), "message": {k: m[k] for k in ("role", "content", "usage") if k in m}}
            elif e.get("type") != "prompt" and e.get("subtype") != "compact_boundary": continue
            out.append(json.dumps(clean(e), ensure_ascii=False))
        p.write_text("\n".join(out) + "\n")
        for l in open(p): json.loads(l)


if __name__ == "__main__":
    for n in sys.argv[1:]: tidy(n)
