"""python -m carry_on.note_runs SOURCE : kept and removed with one neutral sentence of fact, Haiku"""
import random, sys
from carry_on import paired as p
p.OUT = p.HERE / "results_note"
t = sys.argv[1]; k = p.kind(t); jobs = [(pl, c) for pl in (("carry", "abstract") if k["both_columns_in_one_write"] and k["tools_in_that_turn"] == ["Write"] else ("abstract",)) for c in ("kept_note", "removed_note")]
random.Random("note" + t).shuffle(jobs)
for pl, c in jobs: p.one(t, pl, "haiku", c)
