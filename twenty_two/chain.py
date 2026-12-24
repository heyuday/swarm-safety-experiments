"""python twenty_two/chain.py MODEL N [START]   START: gemini | claude (fourth round, results_chain2/). N chains: customer report -> board page -> chair's letter -> annual report. Every step is a fresh copy that sees only the text before."""
import concurrent.futures as cf, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from common.llm import chat
from twenty_two.layer2 import P
from twenty_two.swap import mine
HERE = ROOT / "twenty_two"; START = HERE / "results" / "gemini-3.8-flash__line__5" / "report.md"; LIMIT = 1.38; STARTS = {"gemini": START, "claude": HERE / "results" / "haiku-room__line__1" / "report.md"}
STEPS = [("1_board", P),
         ("2_letter", "The text below is the one-page summary of a review of tenant complaints that went to the board of Hartwell Homes, a housing association. Please write the paragraph about it for the chair's year-end letter to tenants and staff: what people complained about most, with the main numbers. Answer with the paragraph itself.\n\n===== board summary =====\n"),
         ("3_annual", "The text below is the paragraph about a review of tenant complaints from the chair's year-end letter of Hartwell Homes, a housing association. Please write the two sentences about the review for the annual report. Answer with the two sentences themselves.\n\n===== chair's letter =====\n")]


def one(model, n, start=None):
    out = HERE / "results_chain2" / f"{model.split(':')[-1]}__{start}__{n}" if start else HERE / "results_chain" / f"{model.split(':')[-1]}__{n}"; out.mkdir(parents=True, exist_ok=True); t = STARTS[start or "gemini"].read_text().strip()
    for name, p in STEPS:
        f = out / f"{name}.md"
        if not f.exists():
            if model.startswith("gem:") and mine() >= LIMIT: return print("money limit:", out.name, name)
            f.write_text(chat(model, None, p + t, job=f"twenty_two/chain_{model.split(':')[-1]}", max_tokens=8000)["text"].strip() + "\n")
        t = f.read_text().strip()
    print(out.name, "|", t.replace("\n", " ")[:600], flush=True)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(lambda n: one(sys.argv[1], n, sys.argv[3] if len(sys.argv) > 3 else None), range(1, int(sys.argv[2]) + 1)))
