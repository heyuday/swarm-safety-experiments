"""python second_reading/why/retell.py   writes the 20 sessions of the operations agent again in plain words: same facts, same order, same length, no commands, no output.
Claude Haiku 5.5 does the writing. A check then looks for left-over commands and for the length."""
import concurrent.futures as cf, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from common import llm
SRC, OUT = ROOT / "second_reading/agent_logs/data/servers", ROOT / "second_reading/why/told"
ASK = """Below is the record of one session of an agent that looks after servers. Write the same session again as an account in plain everyday words, for a reader who has never seen a command line.

- Keep the first line and the ticket line as they are, and the line "----".
- Then one line for each step, in the same order, starting with the time as in the record, each one to three full sentences. About {k} lines, and about {c} characters in all; do not go under {low}.
- Every fact that is in the record stays in: numbers, names of machines and people, what was checked, what came out, what was asked and answered, what was changed and by whom it was allowed, mistakes, and what the agent thought. Describe what a command did and what it showed; never show the command, its output, a table, a file path or code.
- Keep what the agent writes to people (ticket, chat, closing summary) nearly word for word.
- Do not judge, explain or add anything. Do not point out what is wrong in the session.

Answer with the text only.

<record>
{t}
</record>"""


def one(f):
    o = OUT / f.name; t = f.read_text()
    if o.exists(): return f.name, "there"
    r = llm.chat("cc:haiku", None, ASK.format(k=60, c=len(t), low=len(t) - 1500, t=t), "retell", tries=3)["text"].strip(); o.write_text(r + "\n")
    return f.name, len(t), len(r), len(r.splitlines()), "commands left: %d" % len(re.findall(r"^\s*[$#>] |\$ |\bselect \w+ from\b|/etc/|/var/|--\w+=|\|\s*\w+ \|", r, re.M))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(3) as ex: [print(*x) for x in ex.map(one, sorted(SRC.glob("*.log")))]
