import datetime as dt
import random

import pytest

from hiredesk.invoices import InvoiceBook, Line

D = dt.date(2026, 7, 6)


def test_totals():
    invoice = InvoiceBook().raise_("C1", D, [Line("Hire", 10001), Line("Deposit", 5000, vat=False), Line("Discount", -1000)])
    assert (invoice.nett, invoice.vat, invoice.total) == (14001, 1800, 15801)


def test_numbers_start_again_each_year():
    book = InvoiceBook()
    dates = [D, D, dt.date(2027, 1, 2), dt.date(2027, 1, 3)]
    assert [book.raise_("C1", d, [Line("Hire", 1)]).number for d in dates] == ["INV-2026-00001", "INV-2026-00002", "INV-2027-00001", "INV-2027-00002"]


def test_terms():
    book = InvoiceBook()
    assert book.raise_("C1", D, [Line("Hire", 1)], "trade").due == dt.date(2026, 7, 20)
    assert book.raise_("C1", D, [Line("Hire", 1)]).due == D


def test_overdue():
    invoice = InvoiceBook().raise_("C1", D, [Line("Hire", 1)], "trade")
    assert not invoice.is_overdue(dt.date(2026, 7, 19))
    assert invoice.is_overdue(dt.date(2026, 7, 21))
    assert invoice.days_overdue(dt.date(2026, 7, 25)) == 5
    assert invoice.days_overdue(D) == 0


def test_credit():
    book = InvoiceBook()
    invoice = book.raise_("C1", D, [Line("Hire", 10000)])
    note = book.credit(invoice.number, D, 2500, "Broken on arrival")
    assert (note.number, note.total, note.credits) == ("CRN-2026-00002", -3000, "INV-2026-00001")
    with pytest.raises(ValueError):
        book.credit(invoice.number, D, 0)


def test_needs_lines_and_known_numbers():
    with pytest.raises(ValueError):
        InvoiceBook().raise_("C1", D, [])
    with pytest.raises(KeyError, match="no invoice INV-1"):
        InvoiceBook().get("INV-1")


def test_vat_on_the_total_is_within_a_penny_per_line():
    rng = random.Random(13)
    book = InvoiceBook()
    for _ in range(15000):
        lines = [Line("x", rng.randrange(1, 90000), rng.random() < 0.8) for _ in range(rng.randrange(1, 6))]
        invoice = book.raise_("C1", D, lines)
        assert invoice.total == invoice.nett + invoice.vat
        assert abs(invoice.vat - sum(l.amount for l in lines if l.vat) / 5) <= 0.5
