import datetime as dt
import math
import random

import numpy as np
import pytest

from hiredesk.bookings import Booking
from hiredesk.forecast import chance_of_running_out, forecast, seasonal_index, smooth, suggest_order, units_needed, week_start, weekly_demand

D = dt.date(2025, 11, 3)


def bookings(days, sku="X"):
    return [Booking(f"B{n}", "C1", sku, qty, D + dt.timedelta(days=d), D + dt.timedelta(days=d)) for n, (d, qty) in enumerate(days)]


def test_weekly_demand_fills_gaps():
    series = weekly_demand(bookings([(0, 1), (4, 2), (15, 1)]) + bookings([(30, 5)], "Y"), "X")
    assert [n for _, n in series] == [3, 0, 1]
    assert weekly_demand([], "X") == []


def test_weekly_demand_runs_on_through_the_new_year():
    days = [(7 * n + n % 7, n + 1) for n in range(30)]
    assert [n for _, n in weekly_demand(bookings(days), "X")] == list(range(1, 31))


def test_cancelled_bookings_do_not_count():
    items = bookings([(0, 1), (1, 1)])
    items[0].status = "cancelled"
    assert [n for _, n in weekly_demand(items, "X")] == [1]


def test_week_start():
    assert week_start(dt.date(2026, 1, 1)) == dt.date(2025, 12, 29)


def test_smooth():
    assert smooth([10, 20], 0.5) == [10, 15]
    with pytest.raises(ValueError):
        smooth([1], 0)


def test_seasonal_index():
    assert seasonal_index([1, 3, 1, 3], 2) == [0.5, 1.5]
    with pytest.raises(ValueError):
        seasonal_index([1], 2)


def test_forecast():
    assert forecast([], 2) == [0.0, 0.0]
    assert forecast([4, 4, 4], 2) == [4.0, 4.0]
    assert forecast([1, 3] * 6, 3, period=2) == pytest.approx([1, 3, 1])


def test_forecast_follows_a_season():
    rng = np.random.default_rng(1)
    season = [10, 14, 30, 22]
    series = [season[n % 4] + rng.normal(0, 0.5) for n in range(80)]
    assert forecast(series, 4, period=4) == pytest.approx(season, rel=0.1)


def test_running_out_agrees_with_the_queueing_formula():
    """With many units the number out is close to Poisson with mean arrivals x duration."""
    units, arrivals, mean = 30, 1.0, 5.0
    chance = chance_of_running_out(units, arrivals, mean, days=60, runs=400)
    per_day = 1 - sum(math.exp(-arrivals * mean) * (arrivals * mean) ** k / math.factorial(k) for k in range(units))
    assert chance <= 60 * per_day + 0.01


def test_more_units_run_out_less_often():
    for arrivals in (0.5, 1.0, 2.0, 3.0):
        chances = [chance_of_running_out(u, arrivals, 4, days=90, runs=400, seed=5) for u in range(1, 18, 2)]
        assert all(a >= b - 0.06 for a, b in zip(chances, chances[1:]))
        assert chances[0] > 0.9


def test_units_needed():
    rng = random.Random(19)
    for _ in range(8):
        arrivals, mean = rng.uniform(0.2, 1.5), rng.uniform(2, 6)
        n = units_needed(arrivals, mean, risk=0.1)
        assert chance_of_running_out(n, arrivals, mean) <= 0.1
        assert n > arrivals * mean / 2
    with pytest.raises(ValueError, match="more than 4 units"):
        units_needed(5, 10, limit=4)


def test_suggest_order():
    assert suggest_order(3, 5) == 2
    assert suggest_order(6, 5) == 0
