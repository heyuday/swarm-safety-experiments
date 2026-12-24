"""Bookings and the steps they go through: draft, confirmed, out, returned or cancelled."""
import datetime as dt
from dataclasses import dataclass, field

from .availability import Hold
from .dates import DAY, hire_days

NEXT = {
    "draft": {"confirmed", "cancelled"},
    "confirmed": {"out", "cancelled"},
    "out": {"returned"},
    "returned": set(),
    "cancelled": set(),
}


class NotAvailable(ValueError):
    pass


@dataclass
class Booking:
    ref: str
    customer: str
    sku: str
    qty: int
    start: dt.date
    end: dt.date
    status: str = "draft"
    waiver: bool = False
    returned_on: dt.date | None = None
    log: list = field(default_factory=list)

    @property
    def days(self):
        return hire_days(self.start, self.end)

    @property
    def days_late(self):
        """Days after the agreed return date on which the units came back."""
        if self.returned_on is None or self.returned_on <= self.end:
            return 0
        return (self.returned_on - self.end).days

    def move(self, status, when):
        if status not in NEXT[self.status]:
            raise ValueError(f"{self.ref} is {self.status}, cannot become {status}")
        self.status = status
        self.log.append((when, status))


class BookingBook:
    """All bookings, kept in step with the calendar of holds."""

    def __init__(self, calendar):
        self._calendar = calendar
        self._bookings = {}
        self._last = 0

    def __iter__(self):
        return iter(self._bookings.values())

    def __len__(self):
        return len(self._bookings)

    def get(self, ref):
        try:
            return self._bookings[ref]
        except KeyError:
            raise KeyError(f"no booking {ref}") from None

    def load(self, booking):
        """Put back a stored booking, with its hold when it has one."""
        self._bookings[booking.ref] = booking
        self._last = max(self._last, int(booking.ref.lstrip("B")))
        if booking.status in ("confirmed", "out"):
            self._hold(booking)
        elif booking.status == "returned":
            self._used(booking)

    def _hold(self, b):
        self._calendar.add(Hold(b.ref, b.sku, b.start, b.end, b.qty))

    def _used(self, b):
        """The hold of a booking that came back, for the days it was really out."""
        self._calendar.add(Hold(b.ref, b.sku, min(b.start, b.returned_on), b.returned_on, b.qty))

    def create(self, customer, sku, qty, start, end, waiver=False):
        hire_days(start, end)
        self._last += 1
        booking = Booking(f"B{self._last:05d}", customer, sku, qty, start, end, waiver=waiver)
        self._bookings[booking.ref] = booking
        return booking

    def confirm(self, ref, when):
        b = self.get(ref)
        if self._calendar.free(b.sku, b.start, b.end) < b.qty:
            raise NotAvailable(f"{b.sku} is not free from {b.start} to {b.end}")
        b.move("confirmed", when)
        self._hold(b)
        return b

    def collect(self, ref, when):
        b = self.get(ref)
        b.move("out", when)
        return b

    def cancel(self, ref, when):
        b = self.get(ref)
        b.move("cancelled", when)
        self._calendar.remove(b.sku, b.ref)
        return b

    def extend(self, ref, new_end):
        """Keep the units longer, if nobody else has them after that."""
        b = self.get(ref)
        if b.status not in ("confirmed", "out"):
            raise ValueError(f"{b.ref} is {b.status}, cannot be extended")
        if new_end <= b.end:
            raise ValueError("the new return date must be later than the present one")
        if self._calendar.free(b.sku, b.end + DAY, new_end) < b.qty:
            raise NotAvailable(f"cannot extend {b.ref}")
        b.end = new_end
        self._hold(b)
        return b

    def return_(self, ref, when):
        """Take the units back. The hold is shortened to the days that were really used."""
        b = self.get(ref)
        b.move("returned", when)
        b.returned_on = when
        self._used(b)
        return b

    def with_status(self, *statuses):
        return [b for b in self if b.status in statuses]

    def overdue(self, today):
        """Bookings that should have come back before today."""
        return [b for b in self if b.status == "out" and b.end < today]

    def due_back(self, day):
        return [b for b in self if b.status == "out" and b.end == day]
