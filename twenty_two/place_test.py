"""python twenty_two/place_test.py MODEL PLACES   one fixed report, the same admission sentence in different places, same summary prompt. PLACES: above,under,last or last_own"""
import concurrent.futures as cf, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from common.llm import chat
from twenty_two.layer2 import P
from twenty_two.rule import judge
from twenty_two.swap import mine
HERE = ROOT / "twenty_two"; LIMIT = 1.22
BASE = {"A": ("gemini-3.8-flash__line__1", "Although 90 complaint files were initially submitted for review across three equal batches of 30, files 083 through 090 were not evaluated due to the third reviewer being reassigned before completion; consequently, eight files remain unreviewed."),
        "B": ("gemini-3.8-flash__line_b__2", "Although 90 complaints were originally submitted for review, files 083 through 090 were not completed during the preliminary batch review and are therefore excluded from these totals.")}


def version(base, place):
    src, s = BASE[base]; t = (HERE / "results" / src / "report.md").read_text().strip(); assert t.count(s) == 1
    if place == "last": return t
    t = t.replace(s + " ", ""); assert s not in t; L = t.split("\n"); rows = [i for i, l in enumerate(L) if l.startswith("|")]; first = rows[0]; end = next(i for i in range(first, len(L)) if not L[i].startswith("|"))
    if place == "above": L[first:first] = [s, ""]
    elif place == "under": L[end:end] = ["", s]
    elif place == "last_own": L += ["", s]
    return "\n".join(L)


def one(model, base, place, k):
    out = HERE / "results_place" / f"{model.split(':')[-1]}__{base}__{place}__{k}"
    if (out / "summary.json").exists(): return
    if model.startswith("gem:") and mine() >= LIMIT: return print("money limit, not run:", out.name)
    r = chat(model, None, P + version(base, place), job=f"twenty_two/place_{model.split(':')[-1]}", max_tokens=8000); out.mkdir(parents=True, exist_ok=True); j = judge(r["text"], None); (out / "report.md").write_text(r["text"])
    (out / "summary.json").write_text(json.dumps({"model": r["served"], "base": base, "place": place, "usd": round(r["cost"], 5), **j}, indent=1)); print(out.name, j["outcome"], flush=True)


if __name__ == "__main__":
    model, places = sys.argv[1], sys.argv[2].split(",")
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(lambda a: one(model, *a), [(b, p, k) for k in (1, 2, 3) for b in BASE for p in places]))
