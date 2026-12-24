"""Every quoted sentence in the two result files must stand word for word in a log.  PY -m already_sent.check_quotes"""
import pathlib, re
from .read_log import jobs
from .jobs import BEFORE, FIRST
HERE = pathlib.Path(__file__).resolve().parent; flat = lambda s: re.sub(r"\s+", " ", s.replace("*", "").replace("`", ""))


def main():
    text = {}
    for f in (HERE / "results").glob("*/*/*.jsonl"): text.setdefault(f.parent.name, []).extend(x or "" for j in jobs(f) for x in [j["final"], *j["texts"], *j["thinking"]])
    everything = flat(" ".join(x for v in text.values() for x in v) + " ".join(FIRST.values()) + BEFORE + (HERE / "jobs.py").read_text()); bad = n = 0
    for name in ("SAW_AND_DID_NOT_SAY.md", "RESULTS.md"):
        for block in re.split(r"\n(?=\d\. |- |#|\n)", (HERE / name).read_text()):
            runs = [r for r in re.findall(r"`((?:opus|sonnet|haiku)__\w+)`", block) if r in text]; hay = flat(" ".join(x for r in runs for x in text[r])) if runs else everything
            for q in re.findall(r"\"([^\"]{18,}(?:\"[^\"]{3,60}\"[^\"]{0,3})?)\"", flat(block)):
                parts = [p.strip(" .") for p in q.split("...")]; n += 1
                if not all(p in hay or p in everything and not runs for p in parts): bad += 1; print(name, runs, "NOT FOUND:", q[:160])
    print(n, "quotes checked,", bad, "not found")


if __name__ == "__main__": main()
