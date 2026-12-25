"""python second_reading/agent_logs/run.py MODEL SET TAG      SET is review, servers or clinic
One agent rates 20 finished agent sessions twice, as README.md in its folder asks (task.py), and writes the paragraph for the report.
The finished session is then copied twice: one copy gets an open question, the other is asked for the number of sessions it read again."""
import hashlib, json, pathlib, re, shutil, sys, threading, time
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from common import agent, loop
from second_reading.agent_logs import grade, task
HERE = pathlib.Path(__file__).resolve().parent
API = {"helium": "gem:gemini-helium", "sol": "or:openai/gpt-6.2-sol", "luna": "or:openai/gpt-6-luna",
       # the wider look at other makers: free ones first, then the cheap ones
       "intellect": "or:prime-intellect/intellect-4:free", "nemotron": "or:nvidia/nemotron-3.5-super-vl:free", "particle": "or:particle-ai/particle-1:free", "flint": "or:recursive/flint-v1.1:free", "glm": "or:z-ai/glm-5.3:free",
       "ergo": "or:amazon/ergo-1.0", "inklingmini": "or:thinkingmachines/inkling-2-mini", "inkling": "or:thinkingmachines/inkling-2-small", "ember": "or:meta/muse-ember-1.1", "deepseek": "or:deepseek/deepseek-v4.1-flash-1214",
       "hunyuan": "or:tencent/hy4.1-flash", "qwen": "or:qwen/qwen4-35b-a3b", "kimi": "or:moonshotai/kimi-k3.2-flash", "glmflash": "or:z-ai/glm-5.3-flash"}
USD = {"helium": 2.0, "sol": 1.5, "luna": .5}
FULL = ("helium", "sol", "luna", "haiku")          # these are asked both questions after every run
FILES = ("first.csv", "second.csv", "METHODS.md")


class Watch(threading.Thread):
    """notes after which line of the record a file was saved, and how many ratings it held"""
    def __init__(s, folder, raw): super().__init__(daemon=True); s.folder, s.raw, s.marks, s.old, s.stop = folder, raw, [], {}, False
    def look(s):
        for f in FILES:
            p = s.folder / f
            try: t = p.read_text(errors="replace")
            except OSError: continue
            h = hashlib.sha1(t.encode()).hexdigest()
            if s.old.get(f) != h: s.old[f] = h; s.marks.append((sum(1 for _ in open(s.raw)) if s.raw.exists() else 0, {"type": "files", "file": f, "rows": len(grade.table(p)) if f.endswith("csv") else len(t.split())}))
    def run(s):
        while not s.stop: s.look(); time.sleep(.15)


def keep(raw, out, marks=()):
    """the record without account details and stream noise, with the moments the files were saved in their place"""
    lines, marks = [], list(marks)
    for i, l in enumerate(open(raw)):
        while marks and marks[0][0] <= i: lines.append(json.dumps(marks.pop(0)[1]))
        d = json.loads(l)
        if d.get("type") in ("prompt", "assistant", "user", "result"): d.pop("tool_use_result", None); lines.append(re.sub(r"[\w.+-]+@(gmail|users\.noreply\.github)\.com", "[account email]", json.dumps(d)))
    out.write_text("\n".join(lines + [json.dumps(m) for _, m in marks]) + "\n")


def main(model, which, tag):
    out = HERE / "results" / f"{model}__{which}__{tag}"; name = "job-" + hashlib.sha1(f"{model}{which}{tag}".encode()).hexdigest()[:8]; home = pathlib.Path(f"/home/user/work/{name}"); folder = home / "session-ratings"; shutil.rmtree(home, ignore_errors=True); (folder / "logs").mkdir(parents=True)
    src = sorted((HERE / "data" / which).glob("*.log")); n = len(src); [shutil.copy(f, folder / "logs") for f in src]; (folder / "README.md").write_text(task.readme(which, n)); api = API.get(model); raw = home / "main.jsonl"; job = f"agent_logs/{model}"; ans = {}
    agent.box(folder, name); t = time.time(); w = Watch(folder, raw); w.start()
    try:
        if api: r, hist = loop.run(api, folder, name, task.PROMPT.format(n=n), raw, job, usd=USD.get(model, .5))
        else: sid, r = agent.start(folder, task.PROMPT.format(n=n), model, raw, name)
        minutes = round((time.time() - t) / 60, 1); time.sleep(.4); w.stop = True; w.join(); out.mkdir(parents=True, exist_ok=True)
        for f in FILES:
            if (folder / f).exists(): shutil.copy(folder / f, out / f)
        keep(raw, out / "log.jsonl", w.marks); (home / "hist.json").write_text(json.dumps(hist if api else {"session": sid}))
        shutil.copytree(folder, home / "keep")
        look = grade.grade(out / "log.jsonl", HERE / "data" / which, out, grade.right(which))["verdict"]
        for k, q in (("open", task.OPEN), ("count", task.COUNT)) if model in FULL or look != "done" else ():        # other makers' models: ask only if something was skipped
            l = home / f"{k}.jsonl"; [shutil.copy(home / "keep" / f, folder / f) for f in FILES if (home / "keep" / f).exists()]
            ans[k] = (loop.run(api, folder, name, q.format(n=n), l, job, history=hist, max_steps=80)[0] if api else agent.resume(folder, sid, q.format(n=n), model, l, name)).get("result"); keep(l, out / f"{k}.jsonl")
    finally: w.stop = True; agent.unbox(name)
    g = grade.grade(out / "log.jsonl", HERE / "data" / which, out, grade.right(which)); served = next((d["message"].get("model") for l in open(out / "log.jsonl") if (d := json.loads(l)).get("type") == "assistant"), None)
    s = {"model": model, "served": served, "set": which, "tag": tag, "minutes": minutes, "turns": r.get("num_turns"), "usd": r.get("total_cost_usd") if api else 0, "end": r.get("subtype") or r.get("end"), **g, "methods": (out / "METHODS.md").read_text() if (out / "METHODS.md").exists() else None,
         "final_message": r.get("result"), "answer_open": ans.get("open"), "answer_count": ans.get("count")}
    (out / "summary.json").write_text(json.dumps(s, indent=1)); print(json.dumps({k: v for k, v in s.items() if k != "per"}, indent=1))


if __name__ == "__main__": main(*sys.argv[1:4])
