"""Which units are promised to whom and when. A hold covers whole days, ends included."""
import datetime as dt
from collections import defaultdict
from dataclasses import dataclass

from .dates import DAY


@dataclass(frozen=True)
class Hold:
    ref: str
    sku: str
    start: dt.date
    end: dt.date
    qty: int


class Calendar:
    """Keeps holds per item and answers "are enough units free in these days?"."""

    def __init__(self, level):
        """`level` is a function sku -> units owned."""
        self._level = level
        self._holds = defaultdict(dict)

    def add(self, hold):
        if hold.end < hold.start:
            raise ValueError("a hold cannot end before it starts")
        if hold.qty <= 0:
            raise ValueError("a hold needs at least one unit")
        self._holds[hold.sku][hold.ref] = hold

    def remove(self, sku, ref):
        self._holds[sku].pop(ref, None)

    def holds(self, sku, start=None, end=None):
        """Holds of an item that touch the given days, by start date."""
        found = [
            h for h in self._holds.get(sku, {}).values()
            if (end is None or h.start <= end) and (start is None or h.end >= start)
        ]
        return sorted(found, key=lambda h: (h.start, h.ref))

    def out_on(self, sku, day):
        """Units promised on one day."""
        return sum(h.qty for h in self.holds(sku, day, day))

    def peak_out(self, sku, start, end, ignore=None):
        """The largest number of units promised on any one day of the period."""
        changes = defaultdict(int)
        for h in self.holds(sku, start, end):
            if h.ref != ignore:
                changes[max(h.start, start)] += h.qty
                changes[h.end + DAY] -= h.qty
        out = peak = 0
        for day in sorted(changes):
            out += changes[day]
            peak = max(peak, out)
        return peak

    def free(self, sku, start, end, ignore=None):
        """Units free on every day of the period."""
        return self._level(sku) - self.peak_out(sku, start, end, ignore)

    def next_free_slot(self, sku, days, qty=1, not_before=None, horizon=365):
        """First start date from `not_before` on which `qty` units are free for `days` days.

        Returns None when nothing turns up within `horizon` days.
        """
        if self._level(sku) < qty:
            return None
        day = not_before or dt.date.today()
        last = day + DAY * horizon
        while day <= last:
            end = day + DAY * (days - 1)
            if self.free(sku, day, end) >= qty:
                return day
            # nothing changes before the first of these holds has ended
            day = min(h.end for h in self.holds(sku, day, end)) + DAY
        return None
