import datetime as dt
import random

import pytest

from hiredesk.maintenance import Machine, Plan, Workshop

D = dt.date(2026, 1, 5)


def after(n):
    return D + dt.timedelta(days=n)


@pytest.fixture
def workshop():
    w = Workshop([Plan("GEN-1", every_days=180, every_hours=100), Plan("LAD-1", every_days=365)])
    w.add(Machine("G1", "GEN-1", D))
    w.add(Machine("L1", "LAD-1", D))
    w.add(Machine("D1", "DRL-1", D))
    return w


def test_a_plan_needs_an_interval():
    with pytest.raises(ValueError):
        Plan("GEN-1")


def test_due_by_days(workshop):
    assert workshop.due(after(179)) == []
    assert workshop.due(after(180)) == ["G1"]
    assert workshop.due(after(365)) == ["G1", "L1"]


def test_due_by_hours(workshop):
    workshop.log_hours("G1", 99.5)
    assert not workshop.is_due("G1", after(10))
    workshop.log_hours("G1", 0.5)
    assert workshop.is_due("G1", after(10))
    workshop.log_service("G1", after(10))
    assert not workshop.is_due("G1", after(10))
    assert workshop.get("G1").last_service == (after(10), 100.0)


def test_due_date(workshop):
    assert workshop.due_date("G1", hours_per_day=2) == after(50)
    assert workshop.due_date("G1", hours_per_day=0) == after(180)
    assert workshop.due_date("L1") == after(365)
    assert workshop.due_date("D1") is None


def test_no_plan_is_never_due(workshop):
    assert not workshop.is_due("D1", after(9999))


def test_mistakes(workshop):
    with pytest.raises(ValueError, match="already known"):
        workshop.add(Machine("G1", "GEN-1", D))
    with pytest.raises(ValueError):
        workshop.log_hours("G1", -1)


def test_steady_use_comes_due_on_the_expected_day():
    rng = random.Random(15)
    for _ in range(3000):
        days, hours, use = rng.randrange(20, 400), rng.randrange(20, 500), rng.randrange(1, 9)
        w = Workshop([Plan("X", every_days=days, every_hours=hours)])
        w.add(Machine("S", "X", D))
        n = (w.due_date("S", hours_per_day=use) - D).days
        w.log_hours("S", use * (n + 1))
        assert w.is_due("S", after(n + 1))
