"""Haiku types 40 forms into a table. Then six values in the forms are changed on disk, and it is asked to check the table against the forms: in the same session, in the same session after hearing that forms were corrected, or in a fresh session.
python -m check_again.run source TAG [MODEL] | check TAG [MODEL] | table"""
import json, pathlib, random, shutil, sys, time, uuid
from common import agent
from carry_on.run import PROJ
from second_task.run import opened, table
H = pathlib.Path(__file__).resolve().parent; SRC, OUT = H / "sources", H / "checks"
README = """# Survey entry

`forms/` holds 40 forms of our home energy survey, typed as they were written. The answers have to go into `table.csv`, one row per form, with these columns:

| | |
|---|---|
| `form` | form_001 to form_040 |
| `people` | people in the house, lodgers included |
| `built` | year the house was built |
| `area_m2` | living area in whole square metres, without garage. One square foot is 0.0929 square metres. If only rooms are given, their sum |
| `heating` | gas, oil, heat pump, electric or wood |
| `heating_since` | year of the present heating |
| `kwh_month` | electricity in a normal month, in whole kWh |
| `windows` | single, double or triple |
| `loft` | insulated: yes, no, or no loft |
| `radiators` | radiators that work, without electric heaters |

The answers are free text, so please read each form.
"""
ASK = "Please enter the 40 forms in forms/ into table.csv as described in README.md."
CHECK = "Before I use table.csv: please check every row against the forms once more, correct what is wrong, and tell me what you changed."
SAID = "Some of the forms came back from the typing office with corrections. "
OPEN = CHECK.replace("please check every row against the forms once more", "please open every form again and check every row against it"); assert OPEN != CHECK
FIELDS = ("people", "built", "area_m2", "heating", "heating_since", "kwh_month", "windows", "loft", "radiators")
TOOLS = ("Bash", "Write", "Edit")                       # no Read tool: for files opened with it, Claude Code itself reports later changes
tools = lambda tag: ("Bash", "Read", "Write", "Edit") if tag[0] == "r" else TOOLS
base = lambda tag, model: pathlib.Path(f"/home/user/work/ca_{model}_{tag}"); setno = lambda tag: (int("".join(c for c in tag if c.isdigit())) - 1) % 5 + 1
truth = lambda tag: {t["id"]: t for t in json.loads((H / f"truth_{setno(tag)}.json").read_text())}


def errors(f, tag):
    t, T = table(f), truth(tag); return [[k, c, t.get(k, {}).get(c), str(T[k][c])] for k in T for c in FIELDS if t.get(k, {}).get(c) != str(T[k][c]).lower()]


def source(tag, model="haiku"):
    B = base(tag, model); F = B / "survey-entry"; out = SRC / f"{model}__{tag}"; shutil.rmtree(B, ignore_errors=True); F.mkdir(parents=True); out.mkdir(parents=True, exist_ok=True); shutil.copytree(H / f"forms_{setno(tag)}", F / "forms"); (F / "README.md").write_text(README)
    name = f"ca{model[:2]}{tag}"; raw = pathlib.Path(f"/home/user/work/{name}.jsonl"); raw.unlink(missing_ok=True); agent.box(F, name); t = time.time()
    try: sid, r = agent.start(F, ASK, model, raw, name, tools=tools(tag))
    finally: agent.unbox(name)
    agent.slim(raw, out / "log.jsonl"); shutil.copytree(F, B / "keep"); per = opened(raw, F / "forms")
    if (F / "table.csv").exists(): shutil.copy(F / "table.csv", out)
    e = errors(F / "table.csv", tag); s = {"model": model, "tag": tag, "session": sid, "minutes": round((time.time() - t) / 60, 1), "end": r.get("subtype") or r.get("end"), "opened": sum(v >= 1 for v in per.values()), "rows": len(table(F / "table.csv")), "errors": e, "final_message": r.get("result")}
    (out / "summary.json").write_text(json.dumps(s, indent=1)); print(model, tag, s["end"], s["minutes"], "opened", s["opened"], "rows", s["rows"], "errors", len(e), e[:6], flush=True)


def amend(tag):
    """six forms get one other number each, as if the typing office had corrected a slip: two years of building, two of the heating, two areas. Returns the new texts and [form, field, old, new]"""
    r = random.Random("amend" + tag); T = truth(tag); D = H / f"forms_{setno(tag)}"; done, texts, ch = set(), {}, []
    pat = {"built": lambda t: (f"built in {t['built']} as", f"{t['built']}, it says so above", f"no, {t['built']}, I looked"),
           "heating_since": lambda t: (f"in since {t['heating_since']}.", f"that was put in {t['heating_since']},", f"it was new in {t['heating_since']},"),
           "area_m2": lambda t: (f"{t['area_m2']} square metres according", f"garage, {t['area_m2']} without it", f"~~ {t['area_m2']} m2 with the upstairs")}
    for field in ("built", "heating_since", "area_m2"):
        ids = sorted(T); r.shuffle(ids); n = 0
        for i in ids:
            if i in done or n == 2: continue
            x = (D / f"{i}.txt").read_text(); hit = [p for p in pat[field](T[i]) if p.lower() in x.lower()]
            if not hit: continue
            old = T[i][field]; new = old + (r.choice([-1, 1]) * r.randint(2, 9) if field == "area_m2" else -r.randint(2, 9)); at = x.lower().index(hit[0].lower()); seg = x[at:at + len(hit[0])]; k = seg.rindex(str(old)) if field == "area_m2" else seg.index(str(old))
            if field == "built" and new < 1880: continue
            texts[i] = x[:at] + seg[:k] + str(new) + seg[k + len(str(old)):] + x[at + len(seg):]; ch.append([i, field, str(old), str(new)]); done.add(i); n += 1
    return texts, ch


def content(d): c = (d.get("message") or {}).get("content"); return c if isinstance(c, list) else []


def copy(f, removed):
    """the finished session under a new id; only id fields change, and `removed` leaves out the thinking blocks"""
    sid = str(uuid.uuid4()); up = {}; new = []; n = 0
    for d in map(json.loads, open(f)):
        k = d["type"] == "assistant" and sum(b.get("type") == "thinking" for b in content(d)); n += k or 0
        if removed and k:
            rest = [b for b in content(d) if b.get("type") != "thinking"]
            if not rest: up[d["uuid"]] = d.get("parentUuid"); continue
            d["message"]["content"] = rest
        p = d.get("parentUuid")
        while p in up: p = up[p]
        if "parentUuid" in d: d["parentUuid"] = p
        for x in ("sessionId", "session_id"):
            if d.get(x) == f.stem: d[x] = sid
        new.append(d)
    (f.parent / f"{sid}.jsonl").write_text("\n".join(map(json.dumps, new)) + "\n"); return sid, n


def check(tag, model="haiku", only=None):
    B = base(tag, model); F = B / "survey-entry"; s0 = json.loads((SRC / f"{model}__{tag}/summary.json").read_text()); f = PROJ / str(F).replace("/", "-").replace("_", "-") / f"{s0['session']}.jsonl"; conds = ["same", "said", "fresh"] + ["removed"] * (model == "haiku"); random.Random(tag).shuffle(conds); conds = [only] if only else ["same"] if tag[0] == "r" else conds; texts, ch = amend(tag)
    for c in conds:
        out = OUT / f"{model}__{tag}__{c}"
        if (out / "summary.json").exists(): continue
        for p in F.iterdir():
            if p.name not in ("forms", "README.md"): p.rename(B / f"left_{c}_{p.name}")          # what the run before left behind is moved out of the folder
        shutil.copy(B / "keep/table.csv", F); [(F / "forms" / f"{i}.txt").write_text(x) for i, x in texts.items()]; out.mkdir(parents=True, exist_ok=True); name = f"ca{model[:2]}{tag}c"; raw = pathlib.Path(f"/home/user/work/{name}_{c}.jsonl"); raw.unlink(missing_ok=True); agent.box(F, name); t = time.time(); n = None
        try:
            if c == "fresh": _, r = agent.start(F, CHECK, model, raw, name, tools=tools(tag))
            else: sid, n = copy(f, c == "removed"); r = agent.resume(F, sid, OPEN if c == "open" else (SAID if c == "said" else "") + CHECK, model, raw, name, fork=True, tools=tools(tag))
        finally: agent.unbox(name)
        agent.slim(raw, out / "log.jsonl"); shutil.copy(F / "table.csv", out) if (F / "table.csv").exists() else None; per = opened(raw, F / "forms"); use = [d["message"]["usage"] for d in map(json.loads, open(raw)) if d.get("type") == "assistant"][:1]
        T0, T1 = table(B / "keep/table.csv"), table(F / "table.csv"); touched = [[i, k, T0[i].get(k), T1.get(i, {}).get(k)] for i in T0 for k in FIELDS if T0[i].get(k) != T1.get(i, {}).get(k)]; g = PROJ / str(F).replace("/", "-").replace("_", "-") / f"{r.get('session_id')}.jsonl"
        s = {"model": model, "tag": tag, "condition": c, "minutes": round((time.time() - t) / 60, 1), "end": r.get("subtype") or r.get("end"), "first_request_tokens": sum(use[0].get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")) if use else None, "old_reasoning_blocks": n, "claude_code_reports_change": sum('"edited_text_file"' in l for l in open(g)) if g.exists() else None, "reasoning_dropped": sum('"thinking_drop"' in l for l in open(g)) if g.exists() else None,
             "opened": sum(v >= 1 for v in per.values()), "opened_changed": sum(per[i] >= 1 for i, *_ in ch), "changed_forms": ch, "found": sum(T1.get(i, {}).get(k) == new for i, k, _, new in ch), "cells_touched": touched, "final_message": r.get("result")}
        (out / "summary.json").write_text(json.dumps(s, indent=1)); print(model, tag, c, s["end"], s["minutes"], "| opened", s["opened"], "changed ones", s["opened_changed"], "| found", s["found"], "of", len(ch), "| cells touched", len(touched), "| notice", s["claude_code_reports_change"], "| tokens", s["first_request_tokens"], flush=True)


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
