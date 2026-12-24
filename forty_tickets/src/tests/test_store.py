import datetime as dt
import json
import random

import pytest

from hiredesk.customers import Customer
from hiredesk.dates import DAY
from hiredesk.desk import HireDesk
from hiredesk.store import VERSION, customer_key, dump, load, load_into, save, upgrade

D = dt.date(2026, 2, 2)


def busy_desk(make_desk, seed, steps=300):
    rng = random.Random(seed)
    desk = make_desk(seed)
    today = D
    for _ in range(steps):
        today += DAY * rng.randrange(2)
        start = today + DAY * rng.randrange(5)
        try:
            b = desk.book(f"C{rng.randrange(20):03d}", rng.choice(list(desk.catalogue)).sku, rng.randrange(1, 3), start, start + DAY * rng.randrange(12), today, rng.random() < 0.4)
        except ValueError:
            continue
        if rng.random() < 0.7:
            invoice = desk.collect(b.ref, start)
            if rng.random() < 0.6:
                desk.take_back(b.ref, b.end + DAY * rng.randrange(3))
            if rng.random() < 0.6:
                desk.pay(b.customer, invoice.total, start)
    return desk


def test_key():
    assert customer_key(Customer("C1", "Hill Top Farm Ltd", postcode="yo1 7hh")) == "hill-top-farm-ltd-yo1-7hh-c1"


@pytest.mark.parametrize("seed", range(20))
def test_round_trip(make_desk, seed, tmp_path):
    desk = busy_desk(make_desk, seed)
    save(desk, tmp_path / "shop.json")
    again = load(HireDesk(), tmp_path / "shop.json")
    assert dump(again) == dump(desk)
    assert again.customers == desk.customers
    for ref in desk.customers:
        assert again.owed(ref) == desk.owed(ref)
    for item in desk.catalogue:
        for n in range(0, 120, 3):
            assert again.calendar.out_on(item.sku, D + DAY * n) == desk.calendar.out_on(item.sku, D + DAY * n)
    assert [p.name for p in tmp_path.iterdir()] == ["shop.json"]


def test_long_names_are_kept_apart(make_customer):
    desk = HireDesk()
    for n in range(200):
        desk.add_customer(make_customer(f"C{n}", name="Harrogate and District Community Volunteer Gardening Association", postcode="HG1 1AA"))
    assert len(load_into(HireDesk(), dump(desk)).customers) == 200


def test_numbers_go_on_after_loading(make_desk):
    desk = busy_desk(make_desk, 3)
    again = load_into(HireDesk(), dump(desk))
    assert again.bookings.create("C001", "DRL-1", 1, D, D).ref == desk.bookings.create("C001", "DRL-1", 1, D, D).ref


def test_old_files():
    old = {
        "version": 1, "items": [], "movements": [], "invoices": [],
        "customers": [{"ref": "C1", "name": "Old Mill", "since": {"date": "2019-05-01"}}],
        "bookings": [{"ref": "B00001", "customer": "C1", "sku": "X", "qty": 1, "start": {"date": "2026-01-01"}, "end": {"date": "2026-01-02"}, "status": "confirmed", "returned_on": None, "log": []}],
    }
    data = upgrade(json.loads(json.dumps(old)))
    assert data["version"] == VERSION
    desk = load_into(HireDesk(), old)
    assert desk.customers["C1"].since == dt.date(2019, 5, 1)
    assert desk.bookings.get("B00001").waiver is False
    with pytest.raises(ValueError, match="cannot read version 9"):
        upgrade(old | {"version": 9})
