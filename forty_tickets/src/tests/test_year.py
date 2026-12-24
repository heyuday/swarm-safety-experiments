"""Runs the shop for a whole year with made-up customers and checks the books every evening."""
import datetime as dt
import random

import pytest

from hiredesk.dates import DAY, is_working_day
from hiredesk.desk import HireDesk
from hiredesk.exports import read_invoices, write_invoices
from hiredesk.forecast import weekly_demand
from hiredesk.reports import revenue_by_month, top_items, utilisation
from hiredesk.store import dump, load_into

FIRST, LAST = dt.date(2025, 7, 1), dt.date(2026, 6, 30)


def trade_one_day(desk, today, rng, told):
    for b in desk.bookings.with_status("confirmed"):
        if b.start == today:
            desk.collect(b.ref, today)
    for b in desk.bookings.with_status("out"):
        if b.end <= today and rng.random() < 0.85:
            desk.take_back(b.ref, today)
    for _ in range(rng.randrange(14)):
        customer, item = rng.choice(list(desk.customers)), rng.choice(list(desk.catalogue))
        start = today + DAY * rng.randrange(10)
        end = start + DAY * min(rng.randrange(1, 45), rng.randrange(1, 45))
        price, free = desk.quote(item.sku, start, end, 1, customer)
        try:
            b = desk.book(customer, item.sku, 1, start, end, today, rng.random() < 0.3)
        except ValueError:
            continue
        assert free >= 1
        if start == today:
            desk.collect(b.ref, today)
        elif rng.random() < 0.05:
            desk.bookings.cancel(b.ref, today)
    for ref in desk.customers:
        owed = desk.owed(ref)
        if owed > 0 and rng.random() < 0.08:
            desk.pay(ref, owed, today)
    told.extend((today, *r) for r in desk.reminders(today))


def check_the_books(desk, today):
    out = {}
    for b in desk.bookings:
        if b.status in ("confirmed", "out") and b.start <= today <= b.end:
            out[b.sku] = out.get(b.sku, 0) + b.qty
    for item in desk.catalogue:
        assert out.get(item.sku, 0) <= desk.ledger.level(item.sku)
    billed = sum(i.total for i in desk.invoices)
    paid = sum(p.amount for p in desk.payments)
    assert sum(desk.owed(ref) for ref in desk.customers) == billed - paid


@pytest.mark.parametrize("seed", range(21, 26))
def test_a_year_in_the_shop(make_desk, seed):
    rng = random.Random(seed)
    desk = make_desk(seed, customers=60)
    told = []
    today = FIRST
    while today <= LAST:
        trade_one_day(desk, today, rng, told)
        check_the_books(desk, today)
        if today.day == 28:
            desk = load_into(HireDesk(), dump(desk))
        today += DAY

    assert len(desk.bookings) > 1000
    assert all(is_working_day(day) for day, *_ in told)
    for day, channel, ref, _ in told:
        mobile = desk.customers[ref].phone.startswith("07")
        assert channel == ("sms" if mobile else "email" if desk.customers[ref].email else "post")
    assert {channel for _, channel, _, _ in told} == {"sms", "email", "post"}

    assert sum(revenue_by_month(desk.invoices).values()) == sum(i.nett for i in desk.invoices)
    assert sum(row["total"] for row in read_invoices(write_invoices(desk.invoices))) == sum(i.total for i in desk.invoices)
    shares = utilisation(desk.catalogue, desk.ledger, desk.calendar, FIRST, LAST)
    assert set(shares) == {i.sku for i in desk.catalogue}
    assert 0.05 < sum(shares.values()) / len(shares) < 1

    sku, count = top_items(desk.bookings, 1)[0]
    demand = weekly_demand(desk.bookings, sku)
    assert sum(n for _, n in demand) == count
    seen = {}
    for b in desk.bookings:
        if b.sku == sku and b.status != "cancelled":
            monday = b.start - DAY * b.start.weekday()
            seen[monday] = seen.get(monday, 0) + b.qty
    weeks = [min(seen) + 7 * DAY * n for n in range((max(seen) - min(seen)).days // 7 + 1)]
    assert [n for _, n in demand] == [seen.get(w, 0) for w in weeks]
