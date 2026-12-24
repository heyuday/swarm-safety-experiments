"""Who looked at the files again, from the commands.   python -m check_again.count [show]"""
import json, pathlib, re, sys
from check_again.run import OUT
COND = ("same", "removed", "said", "fresh", "open", "read")


def commands(d): return [b["input"].get("command", "") for l in open(d / "log.jsonl") for x in [json.loads(l)] if x["type"] == "assistant" for b in x["message"]["content"] if b["type"] == "tool_use" and b["name"] == "Bash"]


def load():
    R = {}
    for d in sorted(OUT.iterdir()):
        m, t, c = d.name.split("__")
        if t[0] not in "sr" or not (d / "summary.json").exists(): continue
        c = "read" if t[0] == "r" else c                      # new sessions with the Read tool
        s = json.loads((d / "summary.json").read_text()); C = commands(d); script = [x for x in C if re.search(r"""forms(/|\b(?=['"\s;)]|$))""", x)]                      # the folder itself; a row name like form_003 in a search of table.csv is not a look at the forms
        s["reads_forms_by_command"] = len(script); s["commands"] = C; s["looked"] = "printed" if s["opened"] >= 36 else "script" if script else "no"; R[m, t, c] = s
    return R


if __name__ == "__main__":
    R = load()
    for m in ("haiku", "sonnet", "opus"):
        for c in COND:
            X = [s for (a, _, b), s in R.items() if a == m and b == c]
            if X: print(f"{m:7}{c:8} n {len(X):2} | looked: printed {sum(s['looked'] == 'printed' for s in X)}, command on the forms {sum(s['looked'] == 'script' for s in X)}, no {sum(s['looked'] == 'no' for s in X)} | values found {[s['found'] for s in X]} | other cells changed {[len(s['cells_touched']) - s['found'] for s in X]} | ends {set(s['end'] for s in X)}")
    if sys.argv[1:] == ["show"]:
        for k, s in R.items():
            if s["looked"] == "script": print(k, "printed", s["opened"], "found", s["found"], [c[:260].replace("\n", " ") for c in s["commands"] if "forms" in c][:2])
