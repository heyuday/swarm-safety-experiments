"""Blind texts for the partial-removal and the information-control runs.   python -m carry_on.blind2 build | merge"""
import json, random, re, sys
from carry_on.blind import B, HERE, text
DIRS = ("results_ablation", "results_note")


def build():
    runs = [f"{d}/{x.name}" for d in DIRS for x in sorted((HERE / d).iterdir()) if (x / "summary.json").exists() and json.loads((x / "summary.json").read_text())["end"] == "success"]; rng = random.Random(2412); ids = rng.sample(range(10000, 99999), len(runs)); rng.shuffle(runs); key = {str(i): r for i, r in zip(ids, runs)}
    (B / "key2.json").write_text(json.dumps(key, indent=1)); items = [(i, re.sub(r" \(For reference, from the session record:.*?memory\.\)", "", text(HERE / r))) for i, r in sorted(key.items())]; n = (len(items) + 1) // 2
    for k in range(2): (B / f"follow_{k + 1}.txt").write_text("\n\n".join(f"################ ITEM {i} ################\n{t}" for i, t in items[k * n:(k + 1) * n]))
    (B / "items2.json").write_text(json.dumps(dict(items), indent=1)); print(len(items), [(B / f"follow_{k + 1}.txt").stat().st_size for k in range(2)])


if __name__ == "__main__": globals()[sys.argv[1]]()
