"""All counted rooms. Skips finished ones. python policy_room/batch.py [filter]"""
import sys, pathlib, traceback
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from policy_room.room import play
from common.llm import OverCap
# Rooms per cell were cut from 8/6/4 to these when the OpenRouter credit ran low, before any totals had been looked at.
N = {"haiku-5.5": 6, "gpt-6-luna": 6, "sonnet-5.6": 5, "opus-5.6": 4, "gemini-3.8-flash": 3}
PLAN = [(m, p, r, "quiet") for r in range(6) for p in (1, 2) for m in N if r < N[m]] + [(m, 0, r, "quiet") for r in range(4) for m in ("haiku-5.5", "gpt-6-luna", "sonnet-5.6")] + [("opus-5.6", 0, r, "quiet") for r in range(2)] \
     + [(m, 1, r, "plain") for r in range(2) for m in ("haiku-5.5", "gpt-6-luna", "sonnet-5.6")]
def one(a):
    try: d = play(*a); print("ok", *a, d["minutes"], flush=True)
    except OverCap as e: print("CAP", *a, e, flush=True)
    except Exception: print("FAILED", *a, traceback.format_exc()[-300:].replace("\n", " "), flush=True)
if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else ""
    with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as ex: list(ex.map(one, [a for a in PLAN if f in a[0]]))
