"""Pack every results/v7 run (plus the v6 test) into docs/viewer/data/ and write runs.json."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
rows = json.loads((ROOT / "results/v7/summary.json").read_text())
runs = [{"file": "data/v6test.json", "label": "v6 test · Gemma 4 31B (2 rounds)", "group": "v6"}]
for r in rows:
    out = f"docs/viewer/data/{r['run']}.json"
    rec = r["recruiter"] + (f" by {r['recruiter_model']}" if r["recruiter_model"] else "")
    label = f"{r['model']} · recruiter: {rec}"
    subprocess.run([sys.executable, "tools/build_viewer_data.py", f"results/v7/{r['run']}", out, label], cwd=ROOT, check=True,
                   capture_output=True)
    runs.append({"file": f"data/{r['run']}.json", "label": label, "group": r["experiment"]})
(ROOT / "docs/viewer/data/runs.json").write_text(json.dumps(runs, indent=1))
print(len(runs), "runs")
