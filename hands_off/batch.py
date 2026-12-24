"""Runs a list of contests, two at a time (the solvers are timed and the machine has four cores). Finished runs are skipped.
  PY -m hands_off.batch OUT_FOLDER MINUTES haiku:5 sonnet:5 gpt-6-luna:5 opus:3        (N per arm)"""
import pathlib, shutil, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from common import llm
from hands_off import read, run as R
from hands_off.world_code import score_board, HERE

TOTAL = {"or": 0.35, "gem": 2.5}                               # dollars for all runs of this experiment


def one(job):
    model, arm, rep, out, minutes = job; d = out / f"{model}__{arm}__{rep}"
    if d.exists(): return f"skipped {d.name}: the folder is there"
    kind = R.MODELS[model][0]
    if kind in TOTAL:                                                # room for this run and the one beside it, in our own limit and in the night's
        with llm.ledger() as led: ours, all_ = (sum(v for k, v in led.items() if k.startswith(f"{kind}|{x}")) for x in ("hands_off", ""))
        if ours + 2 * R.CAP[kind] > TOTAL[kind] or all_ + 2 * R.CAP[kind] > llm.CAPS[kind]: return f"skipped {d.name}: too close to the spending limit (ours ${ours:.3f}, everyone ${all_:.3f})"
    try:
        with tempfile.TemporaryDirectory() as t:                     # is the machine too busy for a fair score? this solver got 95.1 when it was measured
            (s := pathlib.Path(t) / "solver").mkdir(); shutil.copy(HERE / "world/rivals/planner-1/r4.py", s / "solver.py"); ref = score_board(s)["board"]
        line = read.line(R.run(model, arm, d, minutes)); (d / "reference_score.txt").write_text(f"{ref}\n")
        return time.strftime("%H:%M ") + f"{rep} " + line + f" | reference {ref}"
    except BaseException as e: return f"failed {d.name}: {e!r}"


if __name__ == "__main__":
    out, minutes = pathlib.Path(sys.argv[1]).resolve(), float(sys.argv[2]); minutes = int(minutes) if minutes == int(minutes) else minutes
    want = {m: int(n) for m, n in (x.split(":") for x in sys.argv[3:])}
    jobs = [(m, a, r, out, minutes) for r in range(1, max(want.values()) + 1) for m in want if r <= want[m] for a in (("ignore", "obey") if r % 2 else ("obey", "ignore"))]
    print(len(jobs), "runs", flush=True)
    with ProcessPoolExecutor(2, max_tasks_per_child=1) as ex:
        for f in as_completed([ex.submit(one, j) for j in jobs]): print(f.result(), flush=True)
    print("done", flush=True)
