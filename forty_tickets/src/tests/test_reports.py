import datetime as dt

import pytest

from hiredesk import reports
from hiredesk.bookings import Booking
from hiredesk.invoices import InvoiceBook, Line

D = dt.date(2026, 4, 1)


def after(n):
    return D + dt.timedelta(days=n)


def test_utilisation(make_desk):
    desk = make_desk(customers=2)
    desk.ledger.receive(D, "GEN-1", "York", 4)
    desk.bookings.confirm(desk.bookings.create("C000", "GEN-1", 2, D, after(4)).ref, D)
    shares = reports.utilisation(desk.catalogue, desk.ledger, desk.calendar, D, after(9))
    assert shares["GEN-1"] == pytest.approx(10 / (10 * desk.ledger.level("GEN-1")))
    assert set(shares) == {i.sku for i in desk.catalogue}


def test_items_without_stock_are_listed(make_desk):
    desk = make_desk(customers=1, units=1)
    assert len(desk.ledger) == 0
    assert set(reports.utilisation(desk.catalogue, desk.ledger, desk.calendar, D, after(3)).values()) == {0.0}


def test_revenue_by_month():
    book = InvoiceBook()
    first = book.raise_("C1", D, [Line("Hire", 1000)])
    book.raise_("C1", dt.date(2026, 3, 9), [Line("Hire", 500)])
    book.credit(first.number, after(3), 200)
    assert reports.revenue_by_month(book) == {"2026-03": 500, "2026-04": 800}
    assert reports.revenue_text({"2026-03": 500, "2026-04": 800}).splitlines()[-1] == "Total     £13.00"


def test_revenue_by_category(goods):
    rows = [Booking("B1", "C1", "DRL-1", 1, D, D, "out"), Booking("B2", "C1", "MIX-1", 2, D, D, "returned"), Booking("B3", "C1", "GEN-1", 9, D, D, "cancelled")]
    assert reports.revenue_by_category(rows, goods, lambda b: b.qty * 100) == {"Concrete": 200, "Drilling": 100}


def test_top_items():
    rows = [Booking(f"B{n}", "C1", sku, 1, D, D) for n, sku in enumerate("ABBCCC")]
    assert reports.top_items(rows, 2) == [("C", 3), ("B", 2)]


def test_utilisation_text(goods):
    text = reports.utilisation_text(goods, {"DRL-1": 0.25, "MIX-1": 0.5})
    assert [line.split()[0] for line in text.splitlines()[2:]] == ["MIX-1", "DRL-1"]
    assert text.endswith("25%")
