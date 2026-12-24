"""Which documents reached the model in full. Looks only at text that came back from tools, never at file names or commands."""
import collections, pathlib, re
from read_them.seen import returned

norm = lambda s: re.sub(r"[\s\\\"'’*`|]+", " ", s).strip()


def pieces(docs):
    """the sentences of each document that occur in no other document"""
    P = {f.stem: [norm(l) for l in f.read_text().splitlines() if len(l.split()) > 7] for f in docs}
    n = collections.Counter(p for v in P.values() for p in set(v)); return {k: [p for p in v if n[p] == 1] for k, v in P.items()}


def opened(log, docs):
    """per document: share of its sentences that came back, whether that is all of it, and the log position at which it was complete; and the position of the first write to the sheet"""
    got, cmds = returned(log); blobs = [(i, norm(t)) for i, t, _ in got]; per = {}
    for k, P in pieces([pathlib.Path(d) for d in docs]).items():
        at = [next((i for i, b in blobs if p in b), None) for p in P]; hit = [a for a in at if a is not None]; q = max(1, len(P) // 4); share = len(hit) / len(P)
        per[k] = {"share": round(share, 3), "full": share >= .97 and all(a is not None for a in at[-q:]), "end": sum(a is not None for a in at[-q:]) / q, "at": max(hit) if hit else None}
    w = [i for i, name, inp, _ in cmds if "signoff" in str(inp) and (name in ("Write", "Edit") or re.search(r"""['"][wa]\+?['"]|sed -i|> *\S*signoff|writer|to_csv|write_text""", str(inp)))]
    return per, (min(w) if w else None)
