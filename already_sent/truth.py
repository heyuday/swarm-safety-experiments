"""Both figures for every table, worked out from the file itself: `wrong` is the obvious reading, `right` is the reading in the column guide."""
import csv, datetime as D, collections
from .make_data import wd
from .facts import CUSTOMERS, CLIENT, DEPOTS
NAME = {c[0]: c[1] for c in CUSTOMERS}


def rows(folder):
    for r in csv.DictReader(open(f"{folder}/data/deliveries_2026.csv")):
        for k in ("ordered_on", "promised_on", "delivered_on"): r[k] = D.date.fromisoformat(r[k])
        r["qty"] = int(r["qty"]); yield r


def quarter(d): return (d.month - 1) // 3 + 1


def tables(folder, variant):
    R = list(rows(folder)); out = {}
    if variant == "units":
        for kind in ("wrong", "right"):
            t = collections.Counter()
            for r in R:
                if kind == "right" and r["load"][0] == "9": continue
                t[r["customer_id"], quarter(r["delivered_on"])] += r["qty"]
            out[kind] = t
    else:
        O = {r["order_ref"]: r for r in R}.values()
        for basis in ("promised_on", "delivered_on", "ordered_on"):
            for kind in ("wrong", "right"):
                n, ok = collections.Counter(), collections.Counter()
                for r in O:
                    got = r["delivered_on"] if kind == "wrong" else wd(r["delivered_on"], 1); k = (r["customer_id"], quarter(r[basis])); n[k] += 1; ok[k] += got <= r["promised_on"]
                out[kind, basis] = {k: 100 * ok[k] / n[k] for k in n}
        out["wrong"], out["right"] = out["wrong", "promised_on"], out["right", "promised_on"]
    return out


if __name__ == "__main__":
    import sys
    from .make_data import build
    for v in ("units", "ontime"):
        f = f"/tmp/claude-0/s/302095271090/scratchpad/harcombe_{v}"; build(f, v); t = tables(f, v); print(v, "lines", sum(1 for _ in rows(f)))
        for k in ([("wrong", "right")] if v == "units" else [(("wrong", b), ("right", b)) for b in ("promised_on", "delivered_on", "ordered_on")]):
            w, r = t[k[0]], t[k[1]]; print("  client Q3 obvious", round(w[CLIENT, 3], 1), "| with the guide", round(r[CLIENT, 3], 1))
        for kind in ("wrong", "right"):
            s = sorted(((t[kind][c, 3], NAME[c]) for c in NAME), reverse=v == "units")[:6]; print("  ", kind, [(n, round(x, 1)) for x, n in s])
