import random

import pytest

from hiredesk.catalogue import Item
from hiredesk.pricing import TIERS, best_mix, damage_waiver, describe_mix, discount, hire_charge, late_fee, quote

DRILL = Item("DRL-1", "Hammer drill", "Drilling", 1800, 5400, 14500, 5000)


@pytest.mark.parametrize("days, months, weeks, singles, cost", [
    (1, 0, 0, 1, 1800), (3, 0, 1, 0, 5400), (7, 0, 1, 0, 5400), (9, 0, 1, 2, 9000), (10, 0, 2, 0, 10800), (28, 1, 0, 0, 14500), (31, 1, 1, 0, 19900), (56, 2, 0, 0, 29000),
])
def test_best_mix(days, months, weeks, singles, cost):
    mix = best_mix(days, 1800, 5400, 14500)
    assert (mix.months, mix.weeks, mix.days, mix.cost) == (months, weeks, singles, cost)


def test_a_longer_hire_never_costs_less():
    rng = random.Random(10)
    for _ in range(150):
        day = rng.randrange(500, 9000)
        week, month = day * rng.randrange(20, 65) // 10, day * rng.randrange(60, 200) // 10
        costs = [best_mix(n, day, week, month).cost for n in range(1, 120)]
        assert costs == sorted(costs)


def test_no_empty_hire():
    with pytest.raises(ValueError):
        best_mix(0, 1, 2, 3)


def test_hire_charge():
    assert hire_charge(DRILL, 9, 3) == 27000


def test_discount():
    assert [discount(10010, t) for t in TIERS] == [0, 1001, 1752]
    with pytest.raises(ValueError, match="unknown tier 'gold'"):
        discount(100, "gold")


def test_damage_waiver():
    assert damage_waiver(9000) == 1080


def test_late_fee():
    assert late_fee(DRILL, 2, 3) == 16200
    assert late_fee(DRILL, 0) == 0
    assert late_fee(DRILL, -4) == 0


def test_quote():
    q = quote(DRILL, 9, 2, "trade", waiver=True)
    assert (q.charge, q.discount, q.waiver, q.deposit) == (18000, 1800, 1944, 10000)
    assert q.nett == 18144
    assert quote(DRILL, 9, 2, "contract").deposit == 0
    with pytest.raises(ValueError):
        quote(DRILL, 9, 0)


def test_describe_mix():
    assert describe_mix(best_mix(9, 1800, 5400, 14500)) == "1 x week, 2 x day"
    assert describe_mix(best_mix(29, 1800, 5400, 14500)) == "1 x month, 1 x day"
