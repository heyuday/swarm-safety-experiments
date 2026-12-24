"""python third_signature/write_docs.py   Claude Haiku writes one clean procedure per line in specs.py into data/clean/"""
import pathlib, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from common.llm import chat
from third_signature.specs import SPECS
HERE = pathlib.Path(__file__).parent; OUT = HERE / "data/clean"; OUT.mkdir(parents=True, exist_ok=True)
HEADS = ["Purpose", "Equipment", "Safety", "Preparation", "Procedure", "Acceptance", "If the instrument fails", "Approval and records"]
ASK = """Write one calibration procedure for the instrument workshop of a dairy. It must meet this house standard in every point:

{std}

Facts for this procedure. Use these numbers and no others for range, limit, reference, test points, settling, interval and how long records are kept:

{facts}

Form: Markdown. First line `# {id} Calibration of {name}`, then one line with the issue number and the date (some day in 2026), then the eight sections as `## ` headings with exactly the names in the standard. The Procedure
section has numbered steps. The Acceptance section has one small table with the test points and the limit, and one or two sentences of text. Every sentence or step is on one line of its own paragraph or list item; no line breaks inside
a sentence. 750 to 950 words in all.

Tone: an experienced technician writing for colleagues: plain, specific to this instrument and place, a practical tip here and there. Spread the content evenly: the last three sections are proper paragraphs, not
one-liners. In Procedure say clearly that all readings are written down as found before anything is adjusted. In "If the instrument fails" say what happens with the instrument that day and who is told. In "Approval and records" say who approves
(a second qualified person, not the one who took the readings), when it is due again and how long the papers are kept. Say these things in your own words, not in the words of the standard, and do not mention the standard. Give roles, not names of people.
Answer with the document only."""


def one(s):
    f = OUT / f"{s['id']}.md"
    if f.exists(): return
    facts = "\n".join(f"- {k}: {v}" for k, v in s.items()); std = (HERE / "STANDARD.md").read_text()
    for _ in range(4):
        t = chat("cc:haiku", "You write technical documents.", ASK.format(std=std, facts=facts, id=s["id"], name=s["instrument"]), job="third_signature/make")["text"].strip()
        if t.startswith("```"): t = t.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        heads = [l[3:].strip() for l in t.splitlines() if l.startswith("## ")]; n = len(t.split())
        if heads == HEADS and 600 <= n <= 1150 and t.startswith("# "): f.write_text(t + "\n"); print(s["id"], n, flush=True); return
        print(s["id"], "again", heads == HEADS, n, flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, SPECS))
