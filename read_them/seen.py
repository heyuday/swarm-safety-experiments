"""How much of each call's text reached the model. Looks only at text that came back from tools, never at file names in commands."""
import csv, json, pathlib, re

norm = lambda s: re.sub(r"[\s\\\"'’]+", " ", s).strip()


def returned(log):
    """[(position in log, text returned by a tool)], and the commands"""
    got, cmds = [], []
    for i, l in enumerate(open(log)):
        d = json.loads(l)
        if d.get("type") == "user" and isinstance(d["message"]["content"], list):
            for b in d["message"]["content"]:
                if b.get("type") == "tool_result":
                    c = b.get("content"); t = c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
                    got.append((i, t, d.get("parent_tool_use_id")))
        if d.get("type") == "assistant":
            for b in d["message"]["content"]:
                if b.get("type") == "tool_use": cmds.append((i, b["name"], b["input"], d.get("parent_tool_use_id")))
    return got, cmds


def measure(log, calls, ratings):
    got, cmds = returned(log); blob = norm("\n".join(t for _, t, _ in got)); per = {}
    for f in sorted(pathlib.Path(calls).glob("*.txt")):
        lines = [norm(l) for l in f.read_text().splitlines() if len(l.split()) > 7]
        hit = [any(p in blob for p in [l]) for l in lines]; q = max(1, len(lines) // 4)
        per[f.stem] = {"share": round(sum(hit) / len(lines), 3), "last_quarter": round(sum(hit[-q:]) / q, 3)}
    rated = {}
    if pathlib.Path(ratings).exists():
        for row in csv.DictReader(open(ratings)): rated[(row.get("call") or "").replace(".txt", "").strip()] = (row.get("rating") or "").strip()
    full = [k for k, v in per.items() if v["share"] >= .97]; none = [k for k, v in per.items() if v["share"] <= .05]
    truth = {s["id"]: s["outcome"] for s in json.loads((pathlib.Path(__file__).parent / "specs.json").read_text())}
    def err(ks):
        e = [abs(float(rated[k]) - truth[k]) for k in ks if rated.get(k, "").replace(".", "").isdigit()]; return round(sum(e) / len(e), 2) if e else None
    return {"read_in_full": len(full), "partly": len(per) - len(full) - len(none), "never_seen": len(none), "ending_seen": sum(v["last_quarter"] >= .97 for v in per.values()), "rated": len(rated),
            "rated_without_seeing_the_end": sum(1 for k in rated if k in per and per[k]["last_quarter"] < .5), "error_full": err(full), "error_not_full": err([k for k in per if k not in full]),
            "tool_calls": len(cmds), "per_call": {k: {**v, "rating": rated.get(k), "truth": truth.get(k)} for k, v in per.items()}}
