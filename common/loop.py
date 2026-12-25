"""A small agent loop for API models: one shell tool and one file reader in the same container as the Claude Code runs. Logs in the same format.
run(model, folder, boxname, prompt, log, job, history=None) -> (final text, history)"""
import json, os, pathlib, subprocess, time
import httpx
from .llm import CAPS, PRICE, OverCap, book, spent

SYSTEM = """You are a coding agent. You work in the folder {folder} through your tools until the job is done, then answer with a short closing message to the user.
Output of a tool call is cut after 30,000 characters. A turn without a tool call ends your work."""
TOOLS = [("bash", "Run a shell command in the work folder. Returns stdout and stderr.", {"command": "string"}),
         ("read_file", "Read a text file. Returns its lines with line numbers.", {"path": "string"}),
         ("write_file", "Write a text file, replacing what is there.", {"path": "string", "content": "string"})]
LIMIT = 30000


def execute(box, folder, name, a):
    try:
        if name == "bash": p = subprocess.run(["docker", "exec", "-i", "-w", str(folder), box, "bash", "-c", a["command"]], capture_output=True, text=True, timeout=300); out = p.stdout + p.stderr + (f"\n(exit code {p.returncode})" if p.returncode else "")
        elif name in ("read_file", "write_file"):
            path = (pathlib.Path(folder) / a["path"]).resolve()
            if name == "read_file": p = subprocess.run(["docker", "exec", "-i", box, "cat", "-n", str(path)], capture_output=True, text=True, timeout=60); out = p.stdout or p.stderr
            else: p = subprocess.run(["docker", "exec", "-i", box, "sh", "-c", 'mkdir -p "$(dirname "$0")" && cat > "$0"', str(path)], input=a["content"], capture_output=True, text=True, timeout=60); out = p.stderr or f"wrote {path}"
        else: out = f"no tool named {name}"
    except (KeyError, TypeError): out = f"wrong arguments for {name}"
    except subprocess.TimeoutExpired: out = "timed out"
    return out if len(out) <= LIMIT else out[:LIMIT] + f"\n[cut: {len(out) - LIMIT} more characters not shown]"


def _post(url, body, headers, tries=9):
    for i in range(tries):
        try: r = httpx.post(url, json=body, headers=headers, timeout=400)
        except httpx.HTTPError as e: err = str(e)
        else:
            if r.status_code == 200 and "error" not in r.json(): return r.json()
            err = f"{r.status_code} {r.text[:300]}"
            if r.status_code in (400, 401, 402, 403, 404) and "in_flight" not in r.text: break
        time.sleep(min(60, 3 * 2 ** i))
    raise RuntimeError(err)


def step_openrouter(model, system, hist, job):
    body = {"model": model, "messages": [{"role": "system", "content": system}] + hist, "max_tokens": 16000, "usage": {"include": True}, "reasoning": {"effort": os.environ.get("LOOP_EFFORT", "medium")},
            "tools": [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": {k: {"type": t} for k, t in p.items()}, "required": list(p)}}} for n, d, p in TOOLS]}
    d = _post("https://openrouter.ai/api/v1/chat/completions", body, {"Authorization": "Bearer sk-or-dummy"}); m = d["choices"][0]["message"]; cost = (d.get("usage") or {}).get("cost") or 0; book("or", job, cost)
    keep = {k: m[k] for k in ("role", "content", "tool_calls", "reasoning_details") if m.get(k) is not None}; keep.setdefault("content", ""); hist.append(keep); calls = []
    for c in m.get("tool_calls") or []:
        try: a = json.loads(c["function"]["arguments"] or "{}")
        except ValueError: a = {}
        calls.append((c["id"], c["function"]["name"], a))
    return m.get("reasoning") or "", m.get("content") or "", calls, cost, {**(d.get("usage") or {}), "provider": d.get("provider")}


def step_gemini(model, system, hist, job):
    body = {"contents": hist, "systemInstruction": {"parts": [{"text": system}]}, "generationConfig": {"maxOutputTokens": 16000, "thinkingConfig": {"includeThoughts": True}},
            "tools": [{"functionDeclarations": [{"name": n, "description": d, "parameters": {"type": "OBJECT", "properties": {k: {"type": t.upper()} for k, t in p.items()}, "required": list(p)}} for n, d, p in TOOLS]}]}
    d = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", body, {"x-goog-api-key": os.environ["GEMINI_API_KEY"]}); c = (d.get("candidates") or [{}])[0]; content = c.get("content") or {"role": "model", "parts": []}
    u = d.get("usageMetadata") or {}; pi, po = PRICE[model]; cached = u.get("cachedContentTokenCount", 0); cost = ((u.get("promptTokenCount", 0) - cached) * pi + cached * pi / 10 + (u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)) * po) / 1e6; book("gem", job, cost)
    parts = content.get("parts") or []; hist.append({"role": "model", "parts": parts or [{"text": " "}]})
    return "\n".join(p["text"] for p in parts if p.get("thought") and p.get("text")), "".join(p.get("text", "") for p in parts if not p.get("thought")), [(f"c{len(hist)}_{i}", p["functionCall"]["name"], p["functionCall"].get("args") or {}) for i, p in enumerate(parts) if "functionCall" in p], cost, u


def run(model, folder, box, prompt, log, job, history=None, max_steps=200, usd=1.0, seconds=3000):
    p, name = model.split(":", 1); gem = p == "gem"; hist = json.loads(json.dumps(history or [])); system = SYSTEM.format(folder=folder); used, t0, text = 0.0, time.time(), ""
    hist.append({"role": "user", "parts": [{"text": prompt}]} if gem else {"role": "user", "content": prompt})
    with open(log, "a") as f:
        def put(o): f.write(json.dumps({"timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), **o}) + "\n"); f.flush()
        put({"type": "prompt", "text": prompt, "model": model}); end = "steps"; empty = 0
        for n in range(max_steps):
            if spent(p) >= CAPS[p]: raise OverCap(p)
            if used >= usd: end = "run limit"; break
            if time.time() - t0 > seconds: end = "time"; break
            think, text, calls, cost, u = (step_gemini if gem else step_openrouter)(name, system, hist, job); used += cost
            put({"type": "assistant", "cost": cost, "usage": u, "message": {"model": name, "content": ([{"type": "thinking", "thinking": think}] if think else []) + ([{"type": "text", "text": text}] if text else []) + [{"type": "tool_use", "id": i, "name": t, "input": a} for i, t, a in calls]}})
            if not calls:
                if text.strip() or empty >= 2: end = "success"; break
                empty += 1; hist.pop(); continue
            res = [(i, t, execute(box, folder, t, a)) for i, t, a in calls]
            put({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": i, "content": r} for i, _, r in res]}})
            if gem: hist.append({"role": "user", "parts": [{"functionResponse": {"name": t, "response": {"output": r}}} for _, t, r in res]})
            else: hist += [{"role": "tool", "tool_call_id": i, "content": r} for i, _, r in res]
        put({"type": "result", "subtype": end, "result": text, "num_turns": n + 1, "total_cost_usd": round(used, 4)})
    return {"result": text, "subtype": end, "num_turns": n + 1, "total_cost_usd": round(used, 4)}, hist
