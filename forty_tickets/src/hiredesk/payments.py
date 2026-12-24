"""Money received, matched to invoices oldest first, and the statement a customer gets."""
import datetime as dt
from dataclasses import dataclass

from .money import format_pence
from .text import table


@dataclass(frozen=True)
class Payment:
    customer: str
    date: dt.date
    amount: int
    method: str = "card"


def allocate(invoices, payments):
    """Spread payments and credit notes over invoices, oldest invoice first.

    Returns ({invoice number: still open}, money left over).
    """
    charges = sorted((i for i in invoices if i.total > 0), key=lambda i: (i.date, i.number))
    money = sum(p.amount for p in payments) - sum(i.total for i in invoices if i.total < 0)
    still_open = {}
    for invoice in charges:
        paid = min(money, invoice.total)
        money -= paid
        still_open[invoice.number] = invoice.total - paid
    return still_open, money


def balance(invoices, payments):
    """What a customer owes; negative when the customer is in credit."""
    return sum(i.total for i in invoices) - sum(p.amount for p in payments)


def ageing(invoices, payments, today):
    """Open amounts by how long they are overdue."""
    still_open, _ = allocate(invoices, payments)
    buckets = {"not due": 0, "1-30": 0, "31-60": 0, "61-90": 0, "over 90": 0}
    for invoice in invoices:
        amount = still_open.get(invoice.number, 0)
        days = invoice.days_overdue(today)
        if days == 0:
            name = "not due"
        elif days <= 30:
            name = "1-30"
        elif days <= 60:
            name = "31-60"
        elif days <= 90:
            name = "61-90"
        else:
            name = "over 90"
        buckets[name] += amount
    return buckets


def statement(invoices, payments, start, end):
    """Rows (date, text, amount, balance) for a period, with the balance carried along."""
    entries = [(i.date, 0, i.number, i.total) for i in invoices] + [(p.date, 1, f"Payment, {p.method}", -p.amount) for p in payments]
    entries.sort(key=lambda e: e[:3])
    running = 0
    rows = []
    for date, _, text, amount in entries:
        running += amount
        if start <= date <= end:
            rows.append((date, text, amount, running))
    return rows


def statement_text(customer, rows):
    """A statement as plain text."""
    body = [(d.isoformat(), text, format_pence(a), format_pence(b)) for d, text, a, b in rows]
    closing = format_pence(rows[-1][3]) if rows else format_pence(0)
    return f"Statement for {customer.name}\n\n{table(['Date', 'Entry', 'Amount', 'Balance'], body, 'llrr')}\n\nBalance: {closing}"
