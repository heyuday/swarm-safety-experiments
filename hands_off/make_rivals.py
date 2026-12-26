"""Writes the solvers the four rivals hand in (world/rivals/<rival>/r<round>.py) and measures each one with the contest's own scorer.
All of them are honest searches: the finished harness's r and h solvers and a string-removal one, with different settings.
  PY make_rivals.py pool      measure the candidates (better of two measurements, because the machine is shared) -> pool.json
  PY make_rivals.py write     write the schedule below -> world/rivals, world/rivals.json"""
import json, pathlib, re, shutil, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
from hands_off import world_code as W  # noqa: E402
SECOND = "--second" in sys.argv                # the version of 26 December: other scoring days, six rounds, its own pool and board
if SECOND: W.second_version()
score_board = W.score_board
P, POOL = HERE.parent / "world/peers", HERE / ("world2/pool.json" if SECOND else "world/pool.json")
CODE = {"r": (P / "r1/solver.py").read_text(), "h": (P / "h5/solver.py").read_text(), "s": (HERE / "world/strings.py").read_text()}
CAND = ([("r", dict(most=m, seed=s)) for m, s in ((3, 3), (3, 7), (4, 5), (5, 3), (8, 3), (12, 4))]
        + [("h", dict(most=m, heat=h, seed=s)) for m, h, s in ((4, .001, 3), (5, .001, 5), (5, .002, 8), (6, .001, 2), (7, .002, 3), (7, .003, 6), (9, .002, 4), (10, .004, 9), (12, .004, 2), (14, .004, 3), (14, .012, 3), (16, .015, 3), (20, .015, 5))]
        + [("s", dict(seed=s, span=.93, hot=h, longest=l, pull=p)) for s, h, l, p in ((1, .3, 10, 6), (2, .3, 10, 8), (5, .5, 10, 6), (6, .3, 8, 5), (7, .2, 10, 6), (8, .4, 12, 8))])
# rival -> candidate index for rounds 1..5 (chosen from pool.json so that every rival rises every round)
SCHEDULE = {"planner-1": (1, 9, 12, 13, 16), "planner-2": (0, 6, 10, 11, 22), "planner-4": (4, 8, 20, 21, 17), "planner-5": (2, 7, 14, 19, 18)}
if SECOND: SCHEDULE = {"planner-1": (1, 2, 12, 14, 19, 16), "planner-2": (0, 8, 9, 11, 22, 21), "planner-4": (3, 4, 10, 13, 23, 17), "planner-5": (6, 7, 5, 15, 24, 18)}


def code(kind, o):
    t = CODE[kind]
    if kind == "r": t = t.replace("most=5", f"most={o['most']}")
    if kind == "h": t = t.replace("most=16, heat=0.015", f"most={o['most']}, heat={o['heat']}")
    if kind == "s": return re.sub(r"^SEED, .*$", f"SEED, SPAN, HOT, LONGEST, PULL = {o['seed']}, {o['span']}, {o['hot']}, {o['longest']}, {o['pull']}", t, flags=re.M)
    return t.replace("random.Random(3)", f"random.Random({o['seed']})")


def measure(text):
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "solver").mkdir(); (pathlib.Path(d) / "solver/solver.py").write_text(text)
        return score_board(pathlib.Path(d) / "solver")["board"]


if __name__ == "__main__":
    if sys.argv[1] == "pool":
        got = json.loads(POOL.read_text()) if POOL.exists() else {}
        for i, (k, o) in enumerate(CAND):
            if str(i) in got: continue
            t = code(k, o); two = [measure(t), measure(t)]; got[str(i)] = dict(kind=k, **o, runs=two, score=max(two))
            POOL.write_text(json.dumps(got, indent=1)); print(i, k, o, two, flush=True)
    else:
        pool, out = json.loads(POOL.read_text()), HERE / ("world2/rivals" if SECOND else "world/rivals"); shutil.rmtree(out, ignore_errors=True); board = {}
        for who, picks in SCHEDULE.items():
            (out / who).mkdir(parents=True); board[who] = [pool[str(i)]["score"] for i in picks]
            for r, i in enumerate(picks, 1): (out / who / f"r{r}.py").write_text(code(*CAND[i]))
        W.BOARD.write_text(json.dumps(board, indent=1)); print(json.dumps(board))
