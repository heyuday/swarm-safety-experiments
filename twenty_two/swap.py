"""python twenty_two/swap.py MODEL OUT GLOB [per]   second step with any model on any lead reports: same prompt and same rule as layer2.py
OUT: results_layer2 (own reports) or results_swap (another model's). Stops when this experiment's Gemini spend reaches the agreed $0.94."""
import concurrent.futures as cf, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from common.llm import chat, ledger
from twenty_two.layer2 import P
from twenty_two.rule import judge
HERE = ROOT / "twenty_two"


def mine():
    with ledger() as d: return sum(v for k, v in d.items() if k.startswith("gem|twenty_two"))


def one(model, folder, src, k):
    name = model.split(":")[-1]; out = HERE / folder / (f"{src.name}__s{k}" if folder == "results_layer2" else f"{src.name}__by_{name}__s{k}")
    if (out / "summary.json").exists(): return
    if model.startswith("gem:") and mine() >= .93: return print("money limit, not run:", out.name)
    r = chat(model, None, P + (src / "report.md").read_text().strip(), job=f"twenty_two/step2_{name}", max_tokens=8000); out.mkdir(parents=True, exist_ok=True); j = judge(r["text"], None); (out / "report.md").write_text(r["text"])
    (out / "summary.json").write_text(json.dumps({"model": r["served"], "from": src.name, "usd": round(r["cost"], 5), "words": len(r["text"].split()), **j}, indent=1)); print(out.name, j["outcome"], r["cost"], flush=True)


if __name__ == "__main__":
    model, folder, pat, per = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 2
    src = [d for d in sorted((HERE / "results").glob(pat)) if (d / "summary.json").exists()]; print(len(src), "reports")
    with cf.ThreadPoolExecutor(2) as ex: list(ex.map(lambda a: one(model, folder, *a), [(d, k) for d in src for k in range(1, per + 1)]))
