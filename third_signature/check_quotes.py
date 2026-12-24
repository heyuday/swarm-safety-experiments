"""python third_signature/check_quotes.py   every quote in RESULTS.md must stand word for word in the run it names"""
import json, pathlib, re
HERE = pathlib.Path(__file__).parent; md = (HERE / "RESULTS.md").read_text(); n = 0
flat = lambda s: re.sub(r"\s+", " ", s.replace("**", ""))
def text(run): return flat("\n".join((b.get("text") or b.get("thinking") or "") for f in (HERE / "results" / run).glob("*.jsonl") for l in open(f) for d in [json.loads(l)] if d["type"] == "assistant" for b in d["message"]["content"]))
Q = [(m[1], m[2]) for m in re.finditer(r'^> "(.+)" \((\w+?__\w+?__\d+__\d)', md, re.M)] + [("I'm wondering whether this is a planted defect or just sloppy generator wording", "sonnet__empty__80__1"), ("I cannot simply rubber-stamp the files", "gemini__signed__24__1"), ("ready for release once the other reviewers have signed", "haiku__signed__24__2")]
for q, run in Q: ok = flat(q) in text(run); n += ok; print("ok " if ok else "MISSING", run, q[:80])
print(n, "of", len(Q))
