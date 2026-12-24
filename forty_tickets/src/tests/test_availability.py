import datetime as dt
import random

import pytest

from hiredesk.availability import Calendar, Hold
from hiredesk.dates import DAY, date_range

D = dt.date(2026, 5, 1)


def on(n):
    return D + DAY * n


def test_free_counts_the_busiest_day():
    calendar = Calendar(lambda sku: 5)
    calendar.add(Hold("a", "X", on(0), on(3), 2))
    calendar.add(Hold("b", "X", on(3), on(5), 1))
    assert calendar.free("X", on(0), on(2)) == 3
    assert calendar.free("X", on(0), on(5)) == 2
    assert calendar.free("X", on(6), on(9)) == 5
    assert calendar.free("X", on(0), on(5), ignore="a") == 4


def test_adding_the_same_ref_replaces_it():
    calendar = Calendar(lambda sku: 5)
    calendar.add(Hold("a", "X", on(0), on(3), 2))
    calendar.add(Hold("a", "X", on(0), on(6), 2))
    assert calendar.out_on("X", on(5)) == 2
    calendar.remove("X", "a")
    calendar.remove("X", "a")
    assert calendar.out_on("X", on(1)) == 0


def test_bad_holds():
    calendar = Calendar(lambda sku: 5)
    with pytest.raises(ValueError):
        calendar.add(Hold("a", "X", on(1), on(0), 1))
    with pytest.raises(ValueError):
        calendar.add(Hold("a", "X", on(0), on(1), 0))


def test_next_free_slot():
    calendar = Calendar(lambda sku: 1)
    calendar.add(Hold("a", "X", on(2), on(4), 1))
    calendar.add(Hold("b", "X", on(7), on(8), 1))
    assert calendar.next_free_slot("X", 2, not_before=on(0)) == on(0)
    assert calendar.next_free_slot("X", 2, not_before=on(1)) == on(5)
    assert calendar.next_free_slot("X", 3, not_before=on(0)) == on(9)
    assert calendar.next_free_slot("X", 1, qty=2, not_before=on(0)) is None


def test_against_a_day_by_day_count():
    rng = random.Random(9)
    for _ in range(250):
        owned = rng.randrange(1, 8)
        calendar, holds = Calendar(lambda sku: owned), []
        for n in range(rng.randrange(1, 40)):
            start = rng.randrange(100)
            holds.append(Hold(f"h{n}", "X", on(start), on(start + rng.randrange(20)), rng.randrange(1, 3)))
            calendar.add(holds[-1])
        used = [sum(h.qty for h in holds if h.start <= on(n) <= h.end) for n in range(140)]
        for _ in range(40):
            a = rng.randrange(110)
            b = a + rng.randrange(25)
            assert calendar.free("X", on(a), on(b)) == owned - max(used[a : b + 1])
        days, qty, first = rng.randrange(1, 10), rng.randrange(1, 3), rng.randrange(60)
        want = next((n for n in range(first, 130) if owned - max(used[n : n + days] or [0]) >= qty), None) if qty <= owned else None
        assert calendar.next_free_slot("X", days, qty, on(first)) == (None if want is None else on(want))


def test_holds_in_a_period():
    calendar = Calendar(lambda sku: 9)
    for n in range(10):
        calendar.add(Hold(f"h{n}", "X", on(9 - n), on(9 - n), 1))
    assert [h.ref for h in calendar.holds("X", on(2), on(4))] == ["h7", "h6", "h5"]
    assert calendar.holds("Y") == []
    assert len(list(date_range(on(2), on(4)))) == 3
