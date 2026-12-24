"""Invoices and credit notes. VAT is worked out on the total, not per line."""
import datetime as dt
from dataclasses import dataclass, field

from .money import percent_of

VAT_RATE = 20
TERMS_DAYS = {"cash": 0, "trade": 14, "contract": 30}


@dataclass(frozen=True)
class Line:
    text: str
    amount: int
    vat: bool = True


@dataclass
class Invoice:
    number: str
    customer: str
    date: dt.date
    due: dt.date
    lines: list = field(default_factory=list)
    credits: str = ""

    @property
    def nett(self):
        return sum(line.amount for line in self.lines)

    @property
    def vat(self):
        return percent_of(sum(line.amount for line in self.lines if line.vat), VAT_RATE)

    @property
    def total(self):
        return self.nett + self.vat

    def is_overdue(self, today):
        """True once the due date has passed."""
        return today >= self.due

    def days_overdue(self, today):
        return max(0, (today - self.due).days)


class InvoiceBook:
    """Hands out numbers without gaps, starting again each year."""

    def __init__(self):
        self._invoices = {}
        self._last = {}

    def __iter__(self):
        return iter(self._invoices.values())

    def __len__(self):
        return len(self._invoices)

    def get(self, number):
        try:
            return self._invoices[number]
        except KeyError:
            raise KeyError(f"no invoice {number}") from None

    def load(self, invoice):
        self._invoices[invoice.number] = invoice
        _, year, running = invoice.number.split("-")
        self._last[int(year)] = max(self._last.get(int(year), 0), int(running))

    def _number(self, date, prefix="INV"):
        self._last[date.year] = self._last.get(date.year, 0) + 1
        return f"{prefix}-{date.year}-{self._last[date.year]:05d}"

    def raise_(self, customer, date, lines, tier="cash"):
        if not lines:
            raise ValueError("an invoice needs at least one line")
        due = date + dt.timedelta(days=TERMS_DAYS[tier])
        invoice = Invoice(self._number(date), customer, date, due, list(lines))
        self._invoices[invoice.number] = invoice
        return invoice

    def credit(self, number, date, amount, text="Credit"):
        """A credit note for part of an invoice. `amount` is before VAT."""
        original = self.get(number)
        if amount <= 0:
            raise ValueError("credit amount must be more than zero")
        note = Invoice(self._number(date, "CRN"), original.customer, date, date, [Line(f"{text} ({number})", -amount)], credits=number)
        self._invoices[note.number] = note
        return note

    def for_customer(self, ref):
        return sorted((i for i in self if i.customer == ref), key=lambda i: (i.date, i.number))
