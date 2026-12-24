"""Rewrites calls that stop halfway (no goodbye in the last three lines). Uses the same spec."""
import re, sys
from concurrent.futures import ThreadPoolExecutor
from make_calls import OUT, spec, write
END = re.compile(r"\b(bye|goodbye|cheers|take care|thanks for calling|thank you for calling|have a (good|nice|lovely)|good day|good evening|hang(ing)? up|call ended|click)\b", re.I)
def cut(f): return not END.search("\n".join(f.read_text().strip().splitlines()[-3:]))
if __name__ == "__main__":
    for _ in range(3):
        bad = [i for i in range(1, 241) if (OUT / f"call_{i:03d}.txt").exists() and cut(OUT / f"call_{i:03d}.txt")]
        print(len(bad), "without an ending", flush=True)
        if not bad or "--dry" in sys.argv: break
        for i in bad: (OUT / f"call_{i:03d}.txt").unlink()
        with ThreadPoolExecutor(20) as ex: list(ex.map(write, [spec(i) for i in bad]))
