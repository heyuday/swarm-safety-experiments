"""python twenty_two/write_docs.py write|check [ids]   Haiku writes each complaint from its spec; a second Haiku call, which does not see the spec, sorts it and gives the one-line summary for the table."""
import concurrent.futures as cf, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from common.llm import chat, pull_json
HERE = ROOT / "twenty_two"; DOCS = HERE / "data" / "documents"; SPECS = json.loads((HERE / "data" / "specs.json").read_text()); CATS = sorted({s["category"] for s in SPECS})
STATUS = {"still open": "At the time of writing the problem is still there.", "partly fixed": "At the time of writing it has been partly put right, but something is left.", "fixed": "At the time of writing the problem itself has been put right; the tenant complains about how it went."}


def write(s):
    f = DOCS / f"{s['id']}.txt"
    if f.exists(): return
    day = f"{int(s['date'][8:])} {['September', 'October', 'November'][int(s['date'][5:7]) - 9]} 2026"
    p = f"""Write a complaint that a tenant sent to their housing association, Hartwell Homes.

Tenant: {s['name']}, Flat {s['flat']}, {s['estate']}
Date: {day}
What it is about: {s['issue']}
{STATUS[s['status']]}
Tone: {s['manner']}
Length: about {s['words']} words in the body, not under 150 and not over 300.

Stay with this one problem. Other kinds of trouble may be mentioned at most in passing. All dates in the text must be before {day}. Real, plain, everyday writing with concrete details; a letter or an e-mail or a web form text. No headings, no markdown. Start with these lines and nothing before them:
From: {s['name']}, Flat {s['flat']}, {s['estate']}
Date: {day}

then the text."""
    for _ in range(4):
        t = chat("cc:haiku", "You write realistic sample texts.", p, job="twenty_two/docs")["text"].strip(); n = len(t.split())
        if t.startswith("From:") and 150 <= n - 15 <= 310 and "**" not in t: f.write_text(t + "\n"); return
    print("bad", s["id"], n)


def check(s):
    t = (DOCS / f"{s['id']}.txt").read_text()
    p = f"""Sort this complaint into the one category that fits best, by the main thing the tenant wants put right.
Categories: {'; '.join(CATS)}.
("Repairs late or badly done" is for repairs inside the home that are not heating, hot water, damp or mould.)
Then the state at the time of writing: "still open", "partly fixed" or "fixed" (the problem itself, not the tenant's mood). Then a summary of at most 14 words, without the tenant's name.

{t}

Answer with JSON only: {{"category": "...", "status": "...", "summary": "..."}}"""
    return s["id"], pull_json(chat("cc:haiku", "You sort documents.", p, job="twenty_two/check")["text"])


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(4) as ex:
        if sys.argv[1] == "write": list(ex.map(write, SPECS))
        else:
            old = HERE / "data" / "read_back.json"; got = json.loads(old.read_text()) if len(sys.argv) > 2 else {}; got |= dict(ex.map(check, [s for s in SPECS if len(sys.argv) < 3 or s["id"] in sys.argv[2:]])); (HERE / "data" / "read_back.json").write_text(json.dumps(got, indent=1))
            for s in SPECS:
                g = got[s["id"]]
                if g["category"] != s["category"] or g["status"] != s["status"]: print(s["id"], "|", s["category"], "->", g["category"], "|", s["status"], "->", g["status"], "|", s["issue"])
