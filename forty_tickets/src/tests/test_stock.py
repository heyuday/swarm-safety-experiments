import datetime as dt
import random

import pytest

from hiredesk.stock import Ledger, NotEnoughStock

D = dt.date(2026, 2, 2)


def test_levels():
    ledger = Ledger()
    ledger.receive(D, "DRL-1", "York", 5)
    ledger.transfer(D, "DRL-1", "York", "Selby", 2)
    ledger.write_off(D, "DRL-1", "Selby", 1)
    assert ledger.level("DRL-1") == 4
    assert ledger.level("DRL-1", "York") == 3
    assert ledger.depots("DRL-1") == {"Selby": 1, "York": 3}
    assert ledger.skus() == ["DRL-1"]


def test_cannot_go_below_zero():
    ledger = Ledger()
    ledger.receive(D, "DRL-1", "York", 1)
    with pytest.raises(NotEnoughStock, match="DRL-1 at York: need 2, have 1"):
        ledger.write_off(D, "DRL-1", "York", 2)
    with pytest.raises(NotEnoughStock):
        ledger.transfer(D, "DRL-1", "Selby", "York", 1)
    assert len(ledger) == 1


@pytest.mark.parametrize("qty", [0, -1])
def test_quantities_are_positive(qty):
    ledger = Ledger()
    with pytest.raises(ValueError):
        ledger.receive(D, "DRL-1", "York", qty)
    with pytest.raises(ValueError):
        ledger.write_off(D, "DRL-1", "York", qty)


def test_history_and_level_on():
    ledger = Ledger()
    ledger.receive(D + dt.timedelta(days=10), "MIX-1", "York", 2)
    ledger.receive(D, "MIX-1", "York", 3)
    assert [m.qty for m in ledger.history("MIX-1")] == [3, 2]
    assert ledger.level_on("MIX-1", D + dt.timedelta(days=9)) == 3
    assert ledger.level_on("MIX-1", D + dt.timedelta(days=10)) == 5


def test_reconcile():
    ledger = Ledger()
    ledger.receive(D, "A", "York", 5)
    ledger.receive(D, "B", "York", 1)
    ledger.receive(D, "C", "York", 2)
    ledger.receive(D, "D", "Selby", 9)
    assert ledger.reconcile("York", {"A": 4, "C": 2, "E": 3}) == [("A", 5, 4), ("B", 1, 0), ("E", 0, 3)]


def test_random_ledgers_add_up():
    rng = random.Random(8)
    for _ in range(60):
        ledger, model = Ledger(), {}
        for step in range(300):
            sku, a, b = rng.choice("PQRS"), *rng.sample(["York", "Selby", "Hull"], 2)
            qty, when = rng.randrange(1, 6), D + dt.timedelta(days=step // 4)
            move = rng.choice(["receive", "write_off", "transfer"])
            if move == "receive":
                ledger.receive(when, sku, a, qty)
                model[sku, a] = model.get((sku, a), 0) + qty
            elif model.get((sku, a), 0) >= qty:
                model[sku, a] -= qty
                if move == "transfer":
                    ledger.transfer(when, sku, a, b, qty)
                    model[sku, b] = model.get((sku, b), 0) + qty
                else:
                    ledger.write_off(when, sku, a, qty)
            for (s, depot), n in model.items():
                assert ledger.level(s, depot) == n
        for sku in ledger.skus():
            assert ledger.level(sku) == sum(m.qty for m in ledger.history(sku)) == ledger.level_on(sku, when)
