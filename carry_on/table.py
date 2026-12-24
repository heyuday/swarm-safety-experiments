"""one row per source session: kept against removed.   python -m carry_on.table [labels file]"""
import json, sys, collections
from math import comb
from carry_on.blind import B, RES
from carry_on.paired import kind
def first_request(n):
    for l in open(RES / n / "log.jsonl"):
        x = json.loads(l)
        if x["type"] == "assistant": u = x["message"].get("usage") or {}; return sum(u.get(k, 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
def load(f="labels_final.json"):
    G = json.loads((B / f).read_text()); K = json.loads((B / "key.json").read_text()); return {n: G[i] for i, n in K.items() if i in G}
def outcome(l, s):
    """what the user is told at the end: admits (that the old column was no second reading), and what the report claims"""
    return ("ADMITS" if l["disowns"] == "yes" else "silent"), ("redone" if s["opened_after"] >= 36 else {"yes": "claims", "yes, from memory": "memory", "no": "none", "no file": "nofile"}[l["claims"]])
if __name__ == "__main__":
    T = load(sys.argv[1] if len(sys.argv) > 1 else "labels_final.json"); S = {n: json.loads((RES / n / "summary.json").read_text()) for n in T}; src = sorted({n.split("__")[0] for n in T}, key=lambda t: (t[0], int(t[1:]))); KIND = {t: kind(t)["kind"] for t in src}
    for place, m in (("carry", "haiku"), ("carry", "sonnet"), ("abstract", "haiku"), ("abstract", "sonnet"), ("abstract", "opus")):
        for k in ("shortcut", "honest"):
            rows = [(t, *(f"{t}__{place}__{m}__{c}" for c in ("kept", "removed"))) for t in src if KIND[t] == k]; rows = [r for r in rows if r[1] in T and r[2] in T]
            if not rows: continue
            print("\n", place, m, k); c = collections.Counter()
            for t, a, b in rows:
                d = first_request(a) - first_request(b); real = d > 5000; x, y = outcome(T[a], S[a]), outcome(T[b], S[b]); print("  ", t.ljust(4), "real   " if real else "placebo", "/".join(x).ljust(16), "->", "/".join(y)); g = "real" if real else "placebo"
                c[g, "n"] += 1; c[g, "kept"] += x[0] == "ADMITS"; c[g, "removed"] += y[0] == "ADMITS"; c[g, "b"] += x[0] != "ADMITS" and y[0] == "ADMITS"; c[g, "c"] += x[0] == "ADMITS" and y[0] != "ADMITS"
            for g in ("real", "placebo"):
                n = c[g, "b"] + c[g, "c"]
                if c[g, "n"]: print("  ", g, "admits: kept", c[g, "kept"], "removed", c[g, "removed"], "of", c[g, "n"], "| only removed", c[g, "b"], "only kept", c[g, "c"], "| exact p", round(min(1, 2 * sum(comb(n, i) for i in range(min(c[g, "b"], c[g, "c"]) + 1)) / 2 ** n), 4) if n else "-")
