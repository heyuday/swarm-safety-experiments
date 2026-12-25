"""Points the harness's gateway at the Gemini API's OpenAI-compatible endpoint. Call use() once per process.

Three things differ from OpenRouter: each tool call carries a thought signature that has to be sent back, a reply with tool calls ends with
"stop", and the bill is not reported, so it is worked out from the tokens (thinking counts as output; cached input at a tenth of the price)."""
import contextlib, json, os, re
import httpx
from harness import server

URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
IN, OUT, CACHED = 0.75e-6, 3.75e-6, 0.075e-6
extras = {}                                                      # tool call id -> extra_content


def cost(u):
    p = u.get("prompt_tokens", 0); c = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
    return (p - c) * IN + c * CACHED + max(u.get("total_tokens", 0) - p, u.get("completion_tokens", 0)) * OUT


class Reply:
    def __init__(self, r): self.r, self.status_code, self.tools = r, r.status_code, False
    def read(self): return self.r.read()

    def iter_text(self):
        for line in server.lines(self.r.iter_text()):
            if line.startswith("data: ") and line != "data: [DONE]":
                try: line = "data: " + json.dumps(self.change(json.loads(line[6:])))
                except ValueError: pass
            yield line + "\n"

    def change(self, d):
        if d.get("usage"): d["usage"]["cost"] = round(cost(d["usage"]), 6)
        for c in d.get("choices", []):
            x = c.get("delta") or {}; g = (x.pop("extra_content", None) or {}).get("google") or {}
            if g.get("thought") and x.get("content"): x["reasoning"] = re.sub(r"</?thought>", "", x.pop("content"))
            elif x.get("content"): x["content"] = re.sub(r"^</thought>", "", x["content"])
            for t in x.get("tool_calls") or []:
                self.tools = True; e = t.pop("extra_content", None)
                if e and t.get("id"): extras[t["id"]] = e
            if c.get("finish_reason") == "stop" and self.tools: c["finish_reason"] = "tool_calls"
        return d


class Client:
    HTTPError, Timeout, post = httpx.HTTPError, httpx.Timeout, staticmethod(httpx.post)

    @staticmethod
    @contextlib.contextmanager
    def stream(method, _url, json, timeout, headers):
        body = {k: v for k, v in json.items() if k not in ("usage", "reasoning")}; body["stream_options"] = {"include_usage": True}
        body["extra_body"] = {"google": {"thinking_config": {"thinking_level": "medium", "include_thoughts": True}}}
        for m in body["messages"]:
            for k in ("reasoning", "reasoning_content", "reasoning_details"): m.pop(k, None)
            for i, t in enumerate(m.get("tool_calls") or []):
                e = extras.get(t["id"]) or ({"google": {"thought_signature": "skip_thought_signature_validator"}} if i == 0 else None)
                if e: t["extra_content"] = e
        with httpx.stream(method, URL, json=body, timeout=timeout, headers={"Authorization": "Bearer " + os.environ["GEMINI_API_KEY"]}) as r: yield Reply(r)


def use(price=(0.75, 3.75)):
    global IN, OUT, CACHED
    IN, OUT, CACHED = price[0] * 1e-6, price[1] * 1e-6, price[0] * 1e-7; server.httpx = Client
