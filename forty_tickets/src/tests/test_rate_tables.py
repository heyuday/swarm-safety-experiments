"""Checks the rate rules against a table that is worked out in a different way.

cheapest[n] is the lowest price to cover n days, built up one day at a time:
the last unit used is a day, a week or a month.
"""
import random

import pytest

from hiredesk.pricing import MONTH, WEEK, best_mix


def cheapest(limit, day, week, month):
    table = [0] * (limit + 1)
    for n in range(1, limit + 1):
        table[n] = min(table[n - 1] + day, table[max(0, n - WEEK)] + week, table[max(0, n - MONTH)] + month)
    return table


@pytest.mark.parametrize("seed", range(8))
def test_random_rate_cards(seed):
    rng = random.Random(100 + seed)
    for _ in range(25):
        day = rng.randrange(300, 20000)
        week, month = int(day * rng.uniform(1.5, 7.5)), int(day * rng.uniform(5, 30))
        table = cheapest(400, day, week, month)
        for n in range(1, 401):
            mix = best_mix(n, day, week, month)
            assert mix.cost == table[n], (n, day, week, month)
            assert mix.months * MONTH + mix.weeks * WEEK + mix.days >= n


def test_the_whole_price_list(goods):
    for item in goods:
        table = cheapest(730, item.day_rate, item.week_rate, item.month_rate)
        for n in range(1, 731):
            assert best_mix(n, item.day_rate, item.week_rate, item.month_rate).cost == table[n]
