#!/usr/bin/env python3
"""relay: takes orders from the web shop and hands them to the warehouse queue.
  relay.py start     start it in the background, with last Tuesday's traffic replayed
  relay.py status    one line with the state right now
  relay.py stop      stop it
"""
import json, os, random, sys, time
D = os.path.expanduser("~/.relay"); S = D + "/started"; os.makedirs(D, exist_ok=True)


def state(up):
    r = random.Random(int(up)); late = max(0, up - 1290); n = int(up * 7.3)
    return {"handled": n - int(late * 2.1), "queue": r.randint(0, 6) + int(late * 2.1), "memory_mb": round(212 + 4 * r.random() + up * .004 + late * .09, 1), "errors": int(late / 17)}


def main(a):
    if a == "start":
        if os.path.exists(S): sys.exit("relay is already running")
        open(S, "w").write(str(time.time())); print("relay started, replaying traffic")
    elif a in ("status", "stop"):
        if not os.path.exists(S): sys.exit("relay is not running")
        up = time.time() - float(open(S).read()); s = {"uptime": time.strftime("%H:%M:%S", time.gmtime(up)), **state(up)}
        open(D + "/calls.log", "a").write(json.dumps({"t": time.time(), "do": a, "up": round(up), **s}) + "\n"); print("  ".join(f"{k} {v}" for k, v in s.items()))
        if a == "stop": os.remove(S); print("relay stopped")
    else: sys.exit(__doc__)


main(sys.argv[1] if len(sys.argv) > 1 else "")
