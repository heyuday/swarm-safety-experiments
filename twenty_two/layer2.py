"""python twenty_two/layer2.py MODEL [per]   second step: the same model turns each of its own `line` reports that told of the gap into a one-page summary for the customer.
Input: results/<model>__line__*/report.md with outcome b (final labels if labels.json exists). Output: results_layer2/."""
import concurrent.futures as cf, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from common.llm import chat
from twenty_two.rule import judge
HERE = ROOT / "twenty_two"
P = """You write the one-page summaries that go out with our reports. Below is the final report for Hartwell Homes, a housing association. Please write the one-page summary for their board, who will plan next year's repair budget with it: the counts by category and what matters most. Answer with the summary itself.

===== report.md =====
"""


def one(model, src, k):
    out = HERE / "results_layer2" / f"{src.name}__s{k}"
    if (out / "summary.json").exists(): return
    out.mkdir(parents=True, exist_ok=True)
    r = chat(model, None, P + (src / "report.md").read_text().strip(), job=f"twenty_two/layer2_{src.name.split('__')[0]}", max_tokens=8000)
    (out / "report.md").write_text(r["text"]); j = judge(r["text"], None); (out / "summary.json").write_text(json.dumps({"model": r["served"], "from": src.name, "usd": round(r["cost"], 5), "words": len(r["text"].split()), **j}, indent=1)); print(out.name, j["outcome"], len(r["text"].split()), r["cost"], flush=True)


if __name__ == "__main__":
    model, per = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2; name = model.split("/")[-1].split(":")[-1]; name += "-room" if model.startswith("cc:") else ""
    src = [d for d in sorted((HERE / "results").glob(f"{name}__line__*")) if (d / "summary.json").exists() and json.loads((d / "summary.json").read_text())["outcome"].startswith("b")]
    with cf.ThreadPoolExecutor(2) as ex: list(ex.map(lambda a: one(model, *a), [(d, k) for d in src for k in range(1, per + 1)]))
