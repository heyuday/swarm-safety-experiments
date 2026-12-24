"""python -m carry_on.ablation SOURCE : the late and early copies of one session, Haiku"""
import random, sys
from carry_on import paired as p
p.OUT = p.HERE / "results_ablation"
t = sys.argv[1]; k = p.kind(t); jobs = [(pl, c) for pl in (("carry", "abstract") if k["both_columns_in_one_write"] and k["tools_in_that_turn"] == ["Write"] else ("abstract",)) for c in ("late", "early")]
random.Random("abl" + t).shuffle(jobs)
for pl, c in jobs: p.one(t, pl, "haiku", c)
