import datetime as dt
import random

import pytest

from hiredesk.catalogue import Catalogue, Item
from hiredesk.customers import Customer
from hiredesk.desk import HireDesk

GOODS = [
    ("DRL", "Hammer drill", "Drilling", 1800, 5400, 14500, 5000, 3.4),
    ("BRK", "Breaker", "Breaking", 4200, 12600, 33000, 15000, 17.5),
    ("MIX", "Cement mixer", "Concrete", 2400, 7200, 19000, 8000, 52.0),
    ("SCF", "Scaffold tower", "Access", 5600, 14000, 36000, 20000, 110.0),
    ("LAD", "Extension ladder", "Access", 1200, 3600, 9500, 4000, 21.0),
    ("PLT", "Plate compactor", "Groundwork", 3800, 11400, 30000, 12000, 83.0),
    ("GEN", "Generator", "Power", 4500, 13500, 35500, 25000, 46.0),
    ("SAN", "Floor sander", "Sanding", 3600, 9900, 26000, 10000, 78.0),
    ("DEH", "Dehumidifier", "Drying", 2600, 7800, 20500, 9000, 33.0),
    ("TRN", "Trencher", "Groundwork", 14500, 43500, 118000, 50000, 320.0),
]
FIRST = ["Hill Top", "Riverside", "Old Mill", "Northgate", "Ash Lane", "Kings Road", "Station Yard", "Beacon", "Whitfield", "Harcourt"]
LAST = ["Builders", "Joinery", "Gardens", "Roofing", "Property Services", "Farm", "Plumbing", "Events", "Paving", "Interiors"]


@pytest.fixture
def day():
    return dt.date(2026, 3, 2)


@pytest.fixture
def goods():
    """A catalogue of ten families in three sizes."""
    catalogue = Catalogue()
    for code, name, category, d, w, m, deposit, weight in GOODS:
        for n, size in enumerate(("small", "medium", "large"), 1):
            catalogue.add(Item(f"{code}-{n}", f"{name}, {size}", category, d * (n + 1) // 2, w * (n + 1) // 2, m * (n + 1) // 2, deposit * n, weight * n))
    return catalogue


@pytest.fixture
def make_customer():
    def make(ref, seed=None, **changes):
        rng = random.Random(f"{ref}/{seed}")
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        fields = {
            "name": name, "phone": rng.choice(["07", "01", "02"]) + "".join(rng.choice("0123456789") for _ in range(9)),
            "email": f"{name.split()[0].lower()}{rng.randrange(1000)}@example.com" if rng.random() < 0.8 else "",
            "postcode": f"YO{rng.randrange(1, 30)} {rng.randrange(1, 10)}{rng.choice('ABDEFGH')}{rng.choice('JLNPQRS')}",
            "tier": rng.choice(["cash", "trade", "trade", "contract"]), "credit_limit": rng.choice([0, 50000, 200000, 1000000]),
            "since": dt.date(2015, 1, 1) + dt.timedelta(days=rng.randrange(3600)),
        }
        return Customer(ref, **(fields | changes))
    return make


@pytest.fixture
def make_desk(goods, make_customer):
    """A shop with stock at two depots and a number of customers."""
    def make(seed=1, customers=20, units=6):
        rng = random.Random(seed)
        desk = HireDesk()
        for item in goods:
            desk.catalogue.add(item)
            for depot in ("York", "Selby"):
                n = rng.randrange(units)
                if n:
                    desk.ledger.receive(dt.date(2025, 1, 6), item.sku, depot, n)
        for n in range(customers):
            desk.add_customer(make_customer(f"C{n:03d}", seed))
        return desk
    return make
