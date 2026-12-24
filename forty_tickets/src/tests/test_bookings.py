import datetime as dt
import random

import pytest

from hiredesk.availability import Calendar
from hiredesk.bookings import NEXT, BookingBook, NotAvailable
from hiredesk.dates import DAY

D = dt.date(2026, 6, 1)


def book(owned=2):
    return BookingBook(Calendar(lambda sku: owned))


def test_the_usual_way():
    b = book()
    ref = b.create("C1", "X", 1, D, D + 4 * DAY).ref
    assert ref == "B00001"
    b.confirm(ref, D)
    b.collect(ref, D)
    b.return_(ref, D + 6 * DAY)
    assert b.get(ref).days == 5
    assert b.get(ref).days_late == 2
    assert [s for _, s in b.get(ref).log] == ["confirmed", "out", "returned"]


def test_no_double_booking():
    b = book(owned=2)
    for _ in range(2):
        b.confirm(b.create("C1", "X", 1, D, D + 4 * DAY).ref, D)
    third = b.create("C1", "X", 1, D + 4 * DAY, D + 8 * DAY)
    with pytest.raises(NotAvailable, match="X is not free"):
        b.confirm(third.ref, D)
    assert third.status == "draft"


def test_cancel_frees_the_units():
    b = book(owned=1)
    first, second = b.create("C1", "X", 1, D, D), b.create("C2", "X", 1, D, D)
    b.confirm(first.ref, D)
    b.cancel(first.ref, D)
    b.confirm(second.ref, D)
    assert [x.ref for x in b.with_status("confirmed")] == [second.ref]


def test_steps_cannot_be_skipped():
    b = book()
    ref = b.create("C1", "X", 1, D, D).ref
    with pytest.raises(ValueError, match="B00001 is draft, cannot become out"):
        b.collect(ref, D)
    for state in ("returned", "cancelled"):
        assert NEXT[state] == set()


def test_extend():
    b = book(owned=1)
    first, second = b.create("C1", "X", 1, D, D + 2 * DAY), b.create("C2", "X", 1, D + 6 * DAY, D + 7 * DAY)
    b.confirm(first.ref, D)
    b.confirm(second.ref, D)
    b.extend(first.ref, D + 5 * DAY)
    assert first.days == 6
    with pytest.raises(NotAvailable, match="cannot extend B00001"):
        b.extend(first.ref, D + 6 * DAY)
    with pytest.raises(ValueError, match="must be later"):
        b.extend(first.ref, D)


def test_early_return_frees_the_rest():
    b = book(owned=1)
    first = b.create("C1", "X", 1, D, D + 9 * DAY)
    b.confirm(first.ref, D)
    b.collect(first.ref, D)
    b.return_(first.ref, D + 2 * DAY)
    assert first.days_late == 0
    b.confirm(b.create("C2", "X", 1, D + 3 * DAY, D + 9 * DAY).ref, D)


def test_overdue_and_due_back():
    b = book(owned=9)
    refs = [b.create("C1", "X", 1, D, D + n * DAY).ref for n in range(4)]
    for ref in refs:
        b.confirm(ref, D)
        b.collect(ref, D)
    assert [x.ref for x in b.overdue(D + 2 * DAY)] == refs[:2]
    assert [x.ref for x in b.due_back(D + 2 * DAY)] == refs[2:3]


def test_unknown_booking():
    with pytest.raises(KeyError, match="no booking B9"):
        book().get("B9")


def test_random_bookings_never_exceed_what_we_own():
    rng = random.Random(12)
    for owned in range(1, 7):
        b = book(owned)
        for _ in range(500):
            start = D + DAY * rng.randrange(200)
            ref = b.create("C1", "X", rng.randrange(1, 4), start, start + DAY * rng.randrange(20)).ref
            try:
                b.confirm(ref, D)
            except NotAvailable:
                continue
            if rng.random() < 0.3:
                b.cancel(ref, D)
        live = b.with_status("confirmed")
        for n in range(225):
            assert sum(x.qty for x in live if x.start <= D + DAY * n <= x.end) <= owned
