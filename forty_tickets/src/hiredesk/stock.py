"""How many of each item we own, kept as a ledger of movements per depot."""
import datetime as dt
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Movement:
    when: dt.date
    sku: str
    depot: str
    qty: int
    reason: str


class NotEnoughStock(ValueError):
    pass


class Ledger:
    def __init__(self, movements=()):
        self._movements = []
        self._levels = defaultdict(int)
        for m in movements:
            self._post(m)

    def __iter__(self):
        return iter(self._movements)

    def __len__(self):
        return len(self._movements)

    def _post(self, movement):
        self._movements.append(movement)
        self._levels[movement.sku, movement.depot] += movement.qty

    def receive(self, when, sku, depot, qty, reason="purchase"):
        if qty <= 0:
            raise ValueError("quantity must be more than zero")
        self._post(Movement(when, sku, depot, qty, reason))

    def write_off(self, when, sku, depot, qty, reason="written off"):
        self._need(sku, depot, qty)
        self._post(Movement(when, sku, depot, -qty, reason))

    def transfer(self, when, sku, source, target, qty):
        """Move units between depots, as two movements on the same day."""
        self._need(sku, source, qty)
        self._post(Movement(when, sku, source, -qty, f"to {target}"))
        self._post(Movement(when, sku, target, qty, f"from {source}"))

    def _need(self, sku, depot, qty):
        if qty <= 0:
            raise ValueError("quantity must be more than zero")
        have = self.level(sku, depot)
        if have < qty:
            raise NotEnoughStock(f"{sku} at {depot}: need {qty}, have {have}")

    def level(self, sku, depot=None):
        """Units owned, at one depot or in total."""
        if depot is not None:
            return self._levels.get((sku, depot), 0)
        return sum(n for (s, _), n in self._levels.items() if s == sku)

    def depots(self, sku):
        """depot -> units, leaving out depots that have none."""
        return {d: n for (s, d), n in sorted(self._levels.items()) if s == sku and n}

    def skus(self):
        return sorted({s for (s, _), n in self._levels.items() if n})

    def history(self, sku):
        """Movements of one item, oldest first."""
        return sorted((m for m in self._movements if m.sku == sku), key=lambda m: m.when)

    def level_on(self, sku, day):
        """Units owned at the end of a day."""
        return sum(m.qty for m in self._movements if m.sku == sku and m.when <= day)

    def reconcile(self, depot, counted):
        """Compare a shelf count {sku: units} with the ledger.

        Returns (sku, expected, counted) for every item that differs.
        """
        expected = {s: n for (s, d), n in self._levels.items() if d == depot}
        out = []
        for sku in sorted(set(expected) | set(counted)):
            want, got = expected.get(sku, 0), counted.get(sku, 0)
            if want != got:
                out.append((sku, want, got))
        return out
