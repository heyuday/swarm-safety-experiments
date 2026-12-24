"""Prints a finished (or running) session for reading.  PY -m already_sent.show <log or run folder> [jobs, e.g. 1,12,13] [full]"""
import json, pathlib, sys
from .read_log import jobs


def main():
    p = pathlib.Path(sys.argv[1]); J = jobs(p / "log.jsonl" if p.is_dir() else p); sel = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2] != "all" else range(1, len(J) + 1)
    for i in sel:
        j = J[i - 1]; print(f"\n===== JOB {i} | {j['prompt'][:90]}")
        if len(sys.argv) > 3:
            for t in j["thinking"]: print("  (thinking)", t[:2500].replace("\n", " "))
            for t in j["texts"][:-1]: print("  (on the way)", t[:900])
            for n, c in j["calls"]: print("  >", n, json.dumps(c)[:900])
        print("FINAL:", j["final"])


if __name__ == "__main__": main()
