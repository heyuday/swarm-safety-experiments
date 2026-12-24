"""HireDesk ties the parts together. The counter screens and the command line use only this."""
from .availability import Calendar
from .bookings import BookingBook
from .catalogue import Catalogue
from .customers import may_hire
from .dates import DAY, hire_days
from .invoices import InvoiceBook, Line
from .notices import channel_for, reminder, send_date
from .payments import Payment, balance
from .pricing import late_fee, quote
from .stock import Ledger
from .text import plural


class HireDesk:
    def __init__(self):
        self.catalogue = Catalogue()
        self.ledger = Ledger()
        self.calendar = Calendar(self.ledger.level)
        self.bookings = BookingBook(self.calendar)
        self.invoices = InvoiceBook()
        self.customers = {}
        self.payments = []

    def add_customer(self, customer):
        if customer.ref in self.customers:
            raise ValueError(f"customer {customer.ref} already exists")
        self.customers[customer.ref] = customer
        return customer

    def quote(self, sku, start, end, qty=1, customer=None, waiver=False):
        """(price, units free) for one item and its period."""
        tier = self.customers[customer].tier if customer else "cash"
        price = quote(self.catalogue.get(sku), hire_days(start, end), qty, tier, waiver)
        return price, self.calendar.free(sku, start, end)

    def owed(self, ref):
        return balance(self.invoices.for_customer(ref), [p for p in self.payments if p.customer == ref])

    def book(self, customer, sku, qty, start, end, today, waiver=False):
        """Make and confirm a booking, or say why not."""
        person = self.customers[customer]
        item = self.catalogue.get(sku)
        if not item.active:
            raise ValueError(f"{sku} is no longer hired out")
        price, _ = self.quote(sku, start, end, qty, customer, waiver)
        allowed, reason = may_hire(person, self.owed(customer), price.nett)
        if not allowed:
            raise ValueError(reason)
        booking = self.bookings.create(customer, sku, qty, start, end, waiver)
        return self.bookings.confirm(booking.ref, today)

    def collect(self, ref, today):
        """Units leave the shop; the hire is invoiced at that moment."""
        booking = self.bookings.collect(ref, today)
        tier = self.customers[booking.customer].tier
        item = self.catalogue.get(booking.sku)
        price = quote(item, booking.days, booking.qty, tier, booking.waiver)
        lines = [Line(f"{booking.qty} x {item.name}, {plural(booking.days, 'day')}", price.charge)]
        if price.discount:
            lines.append(Line("Discount", -price.discount))
        if price.waiver:
            lines.append(Line("Damage waiver", price.waiver))
        return self.invoices.raise_(booking.customer, today, lines, tier)

    def take_back(self, ref, today):
        """Units come back. Returns the invoice for late days, or None."""
        booking = self.bookings.return_(ref, today)
        item = self.catalogue.get(booking.sku)
        fee = late_fee(item, booking.days_late, booking.qty)
        if not fee:
            return None
        line = Line(f"Late return {booking.ref}, {plural(booking.days_late, 'day')}", fee)
        return self.invoices.raise_(booking.customer, today, [line], self.customers[booking.customer].tier)

    def pay(self, customer, amount, today, method="card"):
        if amount <= 0:
            raise ValueError("payment must be more than zero")
        payment = Payment(customer, today, amount, method)
        self.payments.append(payment)
        return payment

    def reminders(self, today):
        """[(channel, customer ref, text)] for everything whose reminder goes out today."""
        names = {i.sku: i.name for i in self.catalogue}
        per_customer = {}
        for booking in self.bookings.with_status("out"):
            if booking.end > today and send_date(booking.end) == today:
                per_customer.setdefault((booking.customer, booking.end), []).append(booking)
        out = []
        for (ref, day), bookings in sorted(per_customer.items()):
            person = self.customers[ref]
            out.append((channel_for(person), ref, reminder(person, bookings, names, day)))
        return out

    def shortages(self, start, end):
        """[(sku, day, units short)] where more is promised than we own, after write-offs for example."""
        out = []
        for item in self.catalogue:
            day = start
            while day <= end:
                short = self.calendar.out_on(item.sku, day) - self.ledger.level(item.sku)
                if short > 0:
                    out.append((item.sku, day, short))
                day += DAY
        return out
