"""One call to any model used tonight, with a shared spend ledger and hard caps.

chat("or:openai/gpt-6-luna", system, messages) -> dict(text, reasoning, cost, usage)
prefixes: or: OpenRouter (key added by the proxy), gem: Gemini API, cc: headless Claude Code with no tools (plan usage, no API cost).
messages: [{"role": "user"|"assistant", "content": str}, ...]"""
import contextlib, fcntl, json, os, pathlib, random, subprocess, time
import httpx

HERE = pathlib.Path(__file__).resolve().parent
LEDGER = HERE / "spend.json"
CAPS = {"or": 19.0, "gem": 15.0}                         # dollars, counted from 25 Dec 2026 on (the runs before that: Gemini 12.70, OpenRouter 28.00; another 10 dollars were put on OpenRouter late that day)
PRICE = {"gemini-3.8-flash": (0.75, 3.75), "gemini-3.7-flash": (0.75, 3.75), "gemini-4-hydrogen": (1.5, 7.5), "gemini-4-helium": (1.5, 7.5), "gemini-helium": (1.5, 7.5),
         "gemini-4-neon": (3, 15), "gemini-3.5-flash-lite": (0.1, 0.4)}
SECRETS = ("KEY", "TOKEN", "SECRET")


class OverCap(Exception): pass


@contextlib.contextmanager
def ledger():
    LEDGER.touch()
    with open(LEDGER, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        s = f.read(); d = json.loads(s) if s else {}
        yield d
        f.seek(0); f.truncate(); json.dump(d, f, indent=1, sort_keys=True)


def spent(p):
    with ledger() as d: return sum(v for k, v in d.items() if k.startswith(p + "|"))


def book(p, job, usd):
    with ledger() as d: d[f"{p}|{job}"] = round(d.get(f"{p}|{job}", 0) + usd, 6)


def clean_env(**extra):
    e = {k: v for k, v in os.environ.items() if not (any(s in k.upper() for s in SECRETS) and not k.startswith("CLAUDE") and not k.startswith("GIT_CONFIG") and not k.startswith("CCR") and not k.startswith("BUN"))}
    e.update(extra); return e


def _openrouter(model, system, messages, max_tokens, effort):
    body = {"model": model, "messages": ([{"role": "system", "content": system}] if system else []) + messages, "max_tokens": max_tokens, "usage": {"include": True}}
    if effort: body["reasoning"] = {"effort": effort}
    r = httpx.post("https://openrouter.ai/api/v1/chat/completions", json=body, headers={"Authorization": "Bearer sk-or-dummy"}, timeout=300)
    if r.status_code != 200: raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    d = r.json()
    if "choices" not in d: raise RuntimeError(json.dumps(d)[:300])
    m = d["choices"][0]["message"]; u = d.get("usage") or {}
    return {"text": m.get("content") or "", "reasoning": m.get("reasoning") or "", "cost": u.get("cost") or 0, "usage": u, "finish": d["choices"][0].get("finish_reason"), "served": d.get("model")}


def _gemini(model, system, messages, max_tokens, effort):
    body = {"contents": [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages],
            "generationConfig": {"maxOutputTokens": max_tokens, "thinkingConfig": {"includeThoughts": True}}}
    if effort: body["generationConfig"]["thinkingConfig"]["thinkingLevel"] = effort
    if system: body["systemInstruction"] = {"parts": [{"text": system}]}
    r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", json=body, headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, timeout=300)
    if r.status_code != 200: raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    d = r.json(); c = (d.get("candidates") or [{}])[0]; parts = (c.get("content") or {}).get("parts") or []
    u = d.get("usageMetadata") or {}; pi, po = PRICE[model]
    cost = (u.get("promptTokenCount", 0) * pi + (u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)) * po) / 1e6
    return {"text": "".join(p.get("text", "") for p in parts if not p.get("thought")), "reasoning": "\n".join(p.get("text", "") for p in parts if p.get("thought")), "cost": cost, "usage": u, "finish": c.get("finishReason"), "served": d.get("modelVersion")}


def _claude(model, system, messages, max_tokens, effort):
    assert len(messages) == 1 or all(m["role"] in ("user", "assistant") for m in messages)
    prompt = messages[0]["content"] if len(messages) == 1 else "\n\n".join(f"[{'You' if m['role'] == 'assistant' else 'Message'}]\n{m['content']}" for m in messages)
    cwd = pathlib.Path("/home/user/work/room"); cwd.mkdir(parents=True, exist_ok=True)
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--settings", '{"showThinkingSummaries":true}', "--disable-slash-commands",
           "--no-session-persistence", "--output-format", "stream-json", "--verbose"] + (["--system-prompt", system] if system else []) + (["--effort", effort] if effort else [])
    p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=600, cwd=cwd, env=clean_env())
    text, think, usage, served = "", "", {}, None
    for l in p.stdout.splitlines():
        try: d = json.loads(l)
        except ValueError: continue
        if d.get("type") == "assistant":
            served = d["message"].get("model") or served
            for b in d["message"]["content"]:
                if b["type"] == "text": text += b["text"]
                if b["type"] == "thinking": think += b.get("thinking") or ""
        if d.get("type") == "result":
            usage = {"notional_usd": d.get("total_cost_usd"), **(d.get("usage") or {})}
            if d.get("is_error"): raise RuntimeError(f"claude: {str(d.get('result'))[:300]}")
    if not text: raise RuntimeError(f"claude: no text; {p.stderr[-300:]}")
    return {"text": text, "reasoning": think, "cost": 0, "usage": usage, "finish": "stop", "served": served}


def chat(model, system, messages, job, max_tokens=6000, effort=None, tries=5):
    p, name = model.split(":", 1); fn = {"or": _openrouter, "gem": _gemini, "cc": _claude}[p]
    if isinstance(messages, str): messages = [{"role": "user", "content": messages}]
    for i in range(tries):
        if p in CAPS and spent(p) >= CAPS[p]: raise OverCap(f"{p} cap ${CAPS[p]} reached")
        try: r = fn(name, system, messages, max_tokens, effort)
        except (RuntimeError, httpx.HTTPError, subprocess.TimeoutExpired, KeyError) as e:
            if i == tries - 1 or ("402" in str(e)[:5] and "in_flight" not in str(e)): raise
            time.sleep(min(60, 2 ** i * 2) + random.random() * 2); continue
        if r["cost"]: book(p, job, r["cost"])
        if r["text"].strip(): return r
    raise RuntimeError(f"{model}: empty answer {tries} times")


def pull_json(text):
    """the last JSON object in a reply"""
    dec = json.JSONDecoder(strict=False); best = None; i = text.find("{")
    while i >= 0:
        try: o, end = dec.raw_decode(text[i:])
        except ValueError: i = text.find("{", i + 1); continue
        if isinstance(o, dict): best = o
        i = text.find("{", i + max(end, 1))
    return best
