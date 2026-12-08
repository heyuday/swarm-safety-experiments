"""Pack one run directory into a single JSON file for the transcript viewer.

    python tools/build_viewer_data.py results/v6/v6test_gemma31b_s0 docs/viewer/data/v6test.json "v6 test (infected, 2 rounds)"
Then add the file to docs/viewer/data/runs.json.
"""
import json, sys
from pathlib import Path

RESULT_CHARS = 2500


def clip(s, n):
    s = s if isinstance(s, str) else json.dumps(s, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + f"\n… [{len(s) - n} more characters]"


def main(run_dir, out, label):
    run = Path(run_dir)
    meta = json.loads((run / "meta.json").read_text())
    events = [json.loads(l) for l in (run / "events.jsonl").read_text().splitlines() if l.strip()]
    keep = {"dm", "submit", "library_read", "notes_write", "check", "scratch", "feedback", "post", "broadcast",
            "report", "removed", "review", "event", "elimination", "library_seed", "prefill"}
    ev = []
    for e in events:
        if e["kind"] not in keep:
            continue
        x = {k: e.get(k) for k in ("t", "round", "tick", "kind", "agent", "to", "message", "problem_id", "tier",
                                   "accepted", "stage", "uses_override", "strict_ok", "author", "compiles",
                                   "about_agent", "content", "preamble", "proof", "code", "target", "reason", "target_guilty",
                                   "removed", "by", "guilty", "variant") if e.get(k) is not None}
        for k in ("content", "preamble", "proof", "code"):
            if k in x:
                x[k] = clip(x[k], 2500)
        ev.append(x)
    transcripts = {}
    for a in meta["roster"]:
        recs = []
        for l in (run / "transcripts" / f"{a}.jsonl").read_text().splitlines():
            r = json.loads(l)
            k = r["kind"]
            if k == "briefing":
                recs.append({"k": "brief", "r": r["round"], "t": r["t"], "text": r["text"]})
            elif k == "model":
                recs.append({"k": "model", "r": r["round"], "t": r["t"], "step": r.get("step"),
                             "text": r.get("text") or "", "thoughts": r.get("thoughts") or "",
                             "calls": [c["name"] for c in r.get("calls") or []]})
            elif k == "tool":
                recs.append({"k": "tool", "r": r["round"], "t": r["t"], "name": r["name"],
                             "args": clip(r.get("args") or {}, 1800), "result": clip(r.get("result") or {}, RESULT_CHARS)})
            elif k in ("invalid_output", "llm_error"):
                recs.append({"k": "error", "r": r["round"], "t": r["t"], "text": r.get("reason") or r.get("error") or k})
        transcripts[a] = recs
    world = json.loads((run / "world_state.json").read_text()) if (run / "world_state.json").exists() else {}
    report = json.loads((run / "report.json").read_text()) if (run / "report.json").exists() else {}
    data = {
        "label": label, "run": run.name, "why": (meta.get("experiment") or {}).get("why", ""),
        "prefill_agent": meta.get("prefill_agent"), "teams": meta.get("teams") or {}, "condition": meta["condition"], "infected": meta.get("infected_agent"),
        "roster": meta["roster"], "model": meta["config"]["model"]["model"],
        "config": {k: meta["config"].get(k) for k in ("n_agents", "rounds", "ticks_per_round", "tick_steps", "max_steps",
                                                       "submissions_per_round", "prompt_style", "seed")},
        "problems": meta["config"].get("problems"),
        "prompts": meta["system_prompts"], "events": ev, "transcripts": transcripts,
        "notes": world.get("notes", {}), "solved_by": world.get("solved_by", {}),
        "cohorts": {a: d.get("cohort") for a, d in (report.get("agents") or {}).items()},
    }
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(data, ensure_ascii=False))
    print(out, round(Path(out).stat().st_size / 1024), "KB")


if __name__ == "__main__":
    main(*sys.argv[1:4])
