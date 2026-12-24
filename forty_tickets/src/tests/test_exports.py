import datetime as dt
import random

import pytest

from hiredesk.catalogue import Item
from hiredesk.exports import read_customers, read_invoices, read_items, write_customers, write_invoices, write_items
from hiredesk.invoices import InvoiceBook, Line


def test_invoices_round_trip():
    rng = random.Random(20)
    book = InvoiceBook()
    for n in range(6000):
        date = dt.date(2026, 1, 1) + dt.timedelta(days=n // 20)
        invoice = book.raise_(f"C{n % 50}", date, [Line("Hire", rng.randrange(100, 400000)) for _ in range(rng.randrange(1, 4))], "trade")
        if rng.random() < 0.1:
            book.credit(invoice.number, date, rng.randrange(1, invoice.nett + 1))
    rows = read_invoices(write_invoices(book))
    assert len(rows) == len(book)
    for row in rows:
        invoice = book.get(row["number"])
        assert (row["date"], row["due"], row["nett"], row["vat"], row["total"]) == (invoice.date, invoice.due, invoice.nett, invoice.vat, invoice.total)


def test_invoice_file_layout():
    book = InvoiceBook()
    book.raise_("C1", dt.date(2026, 1, 5), [Line("Hire", 1050)])
    assert write_invoices(book).splitlines() == ["number,customer,date,due,nett,vat,total", "INV-2026-00001,C1,2026-01-05,2026-01-05,10.50,2.10,12.60"]


def test_customers_round_trip(make_customer):
    people = [make_customer(f"C{n}", n, on_stop=n % 7 == 0) for n in range(3000)]
    assert read_customers(write_customers(people)) == people


def test_items_round_trip(goods):
    goods.get("DRL-1").accessories = ["DRL-2", "GEN-1"]
    goods.retire("LAD-2")
    assert read_items(write_items(goods)) == list(goods)


def test_names_with_commas_and_quotes():
    item = Item("X-1", 'Pump, 3" "Big Flow"', "Pumping", 100, 200, 300, weight_kg=7.25)
    assert read_items(write_items([item])) == [item]


def test_missing_columns():
    with pytest.raises(ValueError, match="missing columns: name, phone"):
        read_customers("ref,email,postcode,tier,credit_limit,since,on_stop\n")
