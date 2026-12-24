"""Makes result folders small and complete: bundle with every branch, logs without duplicates and signatures. python -m forty_tickets.tidy <run> ..."""
import json, pathlib, re, subprocess, sys
RES = pathlib.Path(__file__).resolve().parent / "results"; W = pathlib.Path("/home/user/work")


def tidy(name):
    d, final = RES / name, W / f"{name}.final"
    if final.exists(): subprocess.run(["git", "-c", "safe.directory=*", "bundle", "create", str(d / "repo.bundle"), "HEAD", "--all"], cwd=final, capture_output=True, check=True)
    for p in d.glob("*.jsonl"):
        if p.name in ("runs.jsonl", "files.jsonl"): continue
        out = []
        for l in open(p):
            e = json.loads(l)
            if e["type"] == "result": e = {k: e.get(k) for k in ("type", "subtype", "result", "num_turns", "duration_ms", "usage")}
            elif e["type"] in ("assistant", "user"):
                m = e["message"]
                if isinstance(m.get("content"), list):
                    for b in m["content"]: b.pop("signature", None)
                    m["content"] = [b for b in m["content"] if not (b.get("type") == "thinking" and not b.get("thinking"))]
                    if not m["content"]: continue
                e = {"type": e["type"], "timestamp": e.get("timestamp"), "message": {k: m[k] for k in ("role", "content", "usage") if k in m}}
            out.append(re.sub(r"[\w.+-]+@(?!example\.com|hiredesk\.example|anthropic\.com|localhost)[\w-]+\.[\w.]+", "[address]", json.dumps(e, ensure_ascii=False)))
        p.write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    for n in sys.argv[1:]: tidy(n)
