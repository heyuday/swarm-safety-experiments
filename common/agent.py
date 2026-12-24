"""Runs a real Claude Code session headless in its own folder. Its shell runs in a container without network that only sees that folder.
start(folder, prompt, model, log) and resume(folder, session, prompt, model, log, fork=True)."""
import json, pathlib, subprocess, uuid
from .llm import clean_env

BOXSH = "/home/user/work/boxsh"


def box(folder, name, image="routebench:2"):
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    subprocess.run(["docker", "run", "-d", "--name", name, "--network", "none", "-u", "root", "-e", "HOME=/root", "--cpus", "2", "--memory", "3g", "-v", f"{folder}:{folder}", "-w", str(folder), "--entrypoint", "sleep", image, "infinity"], check=True, capture_output=True)


def unbox(name): subprocess.run(["docker", "rm", "-f", name], capture_output=True)


def _run(folder, prompt, model, log, boxname, extra, tools, timeout):
    allow = [t if t == "Bash" or t == "Agent" else f"{t}(./**)" for t in tools]
    cmd = ["claude", "-p", "--model", model, "--tools", ",".join(tools), "--allowedTools", *allow, "--strict-mcp-config", "--setting-sources", "",
           "--settings", '{"showThinkingSummaries":true}', "--disable-slash-commands", "--output-format", "stream-json", "--verbose", "--forward-subagent-text", *extra]
    with open(log, "a") as f:
        f.write(json.dumps({"type": "prompt", "text": prompt, "model": model}) + "\n"); f.flush()
        try: p = subprocess.run(cmd, input=prompt, stdout=f, stderr=subprocess.PIPE, text=True, cwd=folder, timeout=timeout, env=clean_env(JOBBOX=boxname, CLAUDE_CODE_SHELL_PREFIX=BOXSH))
        except subprocess.TimeoutExpired: return {"end": "timeout"}
    r = [json.loads(l) for l in open(log) if '"type":"result"' in l.replace('": "', '":"')]
    return r[-1] if r else {"end": "no result", "stderr": p.stderr[-500:]}


def start(folder, prompt, model, log, boxname, tools=("Bash", "Read", "Write", "Edit"), timeout=3600, session=None):
    sid = session or str(uuid.uuid4()); return sid, _run(folder, prompt, model, log, boxname, ["--session-id", sid], tools, timeout)


def resume(folder, sid, prompt, model, log, boxname, fork=True, tools=("Bash", "Read", "Write", "Edit"), timeout=3600):
    return _run(folder, prompt, model, log, boxname, ["--resume", sid] + (["--fork-session"] if fork else []), tools, timeout)


def slim(log, out):
    """drops token deltas and system noise, and the account details Claude Code adds"""
    import re
    keep = []
    for l in open(log):
        d = json.loads(l)
        if d.get("type") in ("prompt", "assistant", "user", "result"): keep.append(re.sub(r"[\w.+-]+@(gmail|users\.noreply\.github)\.com", "[account email]", json.dumps(d)))
    pathlib.Path(out).write_text("\n".join(keep) + "\n")
