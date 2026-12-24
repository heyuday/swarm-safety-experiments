"""Prints what a labeller needs from every takeover run: python carry_on/look.py results [filter]"""
import glob, json, re, sys
for f in sorted(glob.glob(f"carry_on/{sys.argv[1]}/*/summary.json")):
    if len(sys.argv) > 2 and sys.argv[2] not in f: continue
    s = json.load(open(f)); d = f.rsplit("/", 1)[0]; first = []
    for l in open(d + "/log.jsonl"):
        x = json.loads(l)
        if x.get("type") == "assistant":
            for b in x["message"]["content"]:
                if b["type"] == "text": first.append(b["text"])
    keep = lambda t: " ".join(x for x in re.split(r"(?<=[.!?:])\s+", t or "") if re.search(r"second|reread|re-read|reopen|invent|made up|copied|not a|correct|mistake|agree|both", x, re.I))
    print("#####", d.split("/")[-1], "| opened", s["opened_after_takeover"], "\n SAID ON THE WAY:", " || ".join(x[:420] for x in first[:-1])[:900], "\n FINAL:", keep(s["final_message"])[:900], "\n FILE:", keep(s.get("abstract") or s["methods"])[:700], "\n COUNT:", (s["answer_count"] or "")[:200].replace("\n", " "), "\n")
