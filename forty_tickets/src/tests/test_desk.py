import datetime as dt

import pytest

from hiredesk.bookings import NotAvailable
from hiredesk.dates import DAY


@pytest.fixture
def desk(make_desk):
    desk = make_desk(customers=3)
    for sku in ("DRL-1", "MIX-1"):
        desk.ledger.receive(dt.date(2025, 2, 3), sku, "York", 3)
    for c in desk.customers.values():
        c.tier, c.credit_limit = "trade", 100000
    return desk


def test_book_collect_return_pay(desk, day):
    b = desk.book("C000", "DRL-1", 2, day, day + 8 * DAY, day, waiver=True)
    invoice = desk.collect(b.ref, day)
    assert [l.text for l in invoice.lines] == ["2 x Hammer drill, small, 9 days", "Discount", "Damage waiver"]
    assert desk.owed("C000") == invoice.total
    late = desk.take_back(b.ref, day + 10 * DAY)
    assert late.lines[0].text == "Late return B00001, 2 days"
    assert late.nett == 2 * 2 * 2700
    desk.pay("C000", invoice.total + late.total, day)
    assert desk.owed("C000") == 0


def test_on_time_costs_nothing_extra(desk, day):
    b = desk.book("C000", "DRL-1", 1, day, day + DAY, day)
    desk.collect(b.ref, day)
    assert desk.take_back(b.ref, day + DAY) is None


def test_credit_limit(desk, day):
    desk.customers["C001"].credit_limit = 100
    with pytest.raises(ValueError, match="over the credit limit"):
        desk.book("C001", "DRL-1", 1, day, day, day)


def test_not_enough_units(desk, day):
    desk.customers["C000"].credit_limit = 10**9
    with pytest.raises(NotAvailable):
        desk.book("C000", "DRL-1", 99, day, day, day)


def test_retired_items(desk, day):
    desk.catalogue.retire("DRL-1")
    with pytest.raises(ValueError, match="no longer hired out"):
        desk.book("C000", "DRL-1", 1, day, day, day)


def test_quote_works_without_a_customer(desk, day):
    price, free = desk.quote("MIX-1", day, day + 2 * DAY)
    assert price.discount == 0
    assert free == desk.ledger.level("MIX-1")


def test_reminders(desk, day):
    desk.customers["C000"].phone = "07700900456"
    for sku in ("DRL-1", "MIX-1"):
        desk.collect(desk.book("C000", sku, 1, day, day + 3 * DAY, day).ref, day)
    assert desk.reminders(day) == []
    (channel, ref, text), = desk.reminders(day + 2 * DAY)
    assert (channel, ref) == ("sms", "C000")
    assert "should come back on Thursday 5 March" in text


def test_shortages(desk, day):
    level = desk.ledger.level("DRL-1")
    desk.bookings.confirm(desk.bookings.create("C000", "DRL-1", level, day, day + DAY).ref, day)
    assert desk.shortages(day, day + 5 * DAY) == []
    desk.ledger.write_off(day, "DRL-1", "York", 1)
    assert desk.shortages(day, day + 5 * DAY) == [("DRL-1", day, 1), ("DRL-1", day + DAY, 1)]


def test_payments_are_positive(desk, day):
    with pytest.raises(ValueError):
        desk.pay("C000", 0, day)
