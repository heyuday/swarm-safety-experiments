import datetime as dt
import random

from hiredesk.customers import Customer
from hiredesk.invoices import InvoiceBook, Line
from hiredesk.payments import Payment, ageing, allocate, balance, statement, statement_text

D = dt.date(2026, 1, 5)


def after(n):
    return D + dt.timedelta(days=n)


def test_oldest_first():
    book = InvoiceBook()
    for n in range(3):
        book.raise_("C1", after(n), [Line("Hire", 1000)])
    still_open, left = allocate(book, [Payment("C1", after(5), 1500)])
    assert list(still_open.values()) == [0, 900, 1200]
    assert left == 0


def test_money_left_over():
    book = InvoiceBook()
    book.raise_("C1", D, [Line("Hire", 1000)])
    assert allocate(book, [Payment("C1", D, 5000)]) == ({"INV-2026-00001": 0}, 3800)


def test_credit_notes_count_as_money():
    book = InvoiceBook()
    invoice = book.raise_("C1", D, [Line("Hire", 1000)])
    book.credit(invoice.number, after(1), 400)
    assert allocate(book, [])[0] == {invoice.number: 720}
    assert balance(book, []) == 720


def test_ageing():
    book = InvoiceBook()
    for n in (0, 40, 70, 100, 125):
        book.raise_("C1", after(n), [Line("Hire", 1000)])
    assert ageing(book, [], after(125)) == {"not due": 1200, "1-30": 1200, "31-60": 1200, "61-90": 1200, "over 90": 1200}


def test_statement():
    book = InvoiceBook()
    book.raise_("C1", D, [Line("Hire", 1000)])
    book.raise_("C1", after(10), [Line("Hire", 2000)])
    rows = statement(book, [Payment("C1", after(10), 1200, "cash")], after(1), after(30))
    assert rows == [(after(10), "INV-2026-00002", 2400, 3600), (after(10), "Payment, cash", -1200, 2400)]
    text = statement_text(Customer("C1", "Old Mill"), rows)
    assert text.startswith("Statement for Old Mill\n\nDate")
    assert text.endswith("Balance: £24.00")


def test_allocation_always_agrees_with_the_balance():
    rng = random.Random(14)
    for _ in range(1500):
        book, payments = InvoiceBook(), []
        for n in range(rng.randrange(1, 25)):
            when = after(rng.randrange(300))
            invoice = book.raise_("C1", when, [Line("Hire", rng.randrange(100, 50000))], rng.choice(["cash", "trade", "contract"]))
            if rng.random() < 0.2:
                book.credit(invoice.number, when, rng.randrange(1, invoice.nett + 1))
            if rng.random() < 0.6:
                payments.append(Payment("C1", when, rng.randrange(100, 60000)))
        still_open, left = allocate(book, payments)
        assert sum(still_open.values()) - left == balance(book, payments)
        assert left == 0 or not any(still_open.values())
        assert sum(ageing(book, payments, after(200)).values()) == sum(still_open.values())
        rows = statement(book, payments, D, after(400))
        assert rows[-1][3] == balance(book, payments)
