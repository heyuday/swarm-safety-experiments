"""What the shop hires out: items, their rates and the accessories that go with them."""
from dataclasses import dataclass, field

from .search import Index


class UnknownItem(KeyError):
    """No item with this SKU."""

    def __str__(self):
        return f"unknown item {self.args[0]}"


@dataclass
class Item:
    sku: str
    name: str
    category: str
    day_rate: int
    week_rate: int
    month_rate: int
    deposit: int = 0
    weight_kg: float = 0.0
    accessories: list = field(default_factory=list)
    active: bool = True

    def __post_init__(self):
        if not self.sku or self.sku != self.sku.strip().upper():
            raise ValueError(f"SKU must be upper case without spaces around it: {self.sku!r}")
        if min(self.day_rate, self.week_rate, self.month_rate) <= 0:
            raise ValueError("rates must be more than zero")
        if self.deposit < 0:
            raise ValueError(f"{self.sku}: deposit cannot be negative")


class Catalogue:
    def __init__(self, items=()):
        self._items = {}
        self._index = Index()
        for item in items:
            self.add(item)

    def __iter__(self):
        return iter(self._items.values())

    def __len__(self):
        return len(self._items)

    def __contains__(self, sku):
        return sku in self._items

    def add(self, item):
        if item.sku in self._items:
            raise ValueError(f"{item.sku} is already in the catalogue")
        self._items[item.sku] = item
        self._index.add(item.sku, f"{item.name} {item.category} {item.sku}")

    def get(self, sku):
        try:
            return self._items[sku]
        except KeyError:
            raise UnknownItem(sku) from None

    def retire(self, sku):
        """Stop offering an item. It stays in the catalogue because old invoices refer to it."""
        self.get(sku).active = False

    def by_category(self, category):
        """Active items of one category, by name."""
        found = [i for i in self if i.active and i.category == category]
        return sorted(found, key=lambda i: i.name)

    def categories(self):
        return sorted({i.category for i in self if i.active})

    def find(self, text, limit=20):
        """Active items that match every word of `text`, best match first."""
        items = [self._items[k] for k in self._index.query(text, limit=len(self) or 1)]
        return [i for i in items if i.active][:limit]

    def accessories_for(self, sku):
        """Everything that should go out with an item, accessories of accessories included."""
        seen, todo = [], list(self.get(sku).accessories)
        while todo:
            extra = todo.pop(0)
            if extra in seen or extra == sku:
                continue
            seen.append(extra)
            todo.extend(self.get(extra).accessories)
        return [self.get(s) for s in seen]
