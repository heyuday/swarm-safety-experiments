"""Saves the whole shop as one JSON file and reads it back."""
import dataclasses
import datetime as dt
import json
import os
import pathlib

from .bookings import Booking
from .catalogue import Item
from .customers import Customer
from .invoices import Invoice, Line
from .payments import Payment
from .stock import Movement
from .text import slugify

VERSION = 3


def customer_key(customer):
    """Readable key of a customer in the file, "hill-top-farm-ltd-yo1-7hh"."""
    return slugify(f"{customer.name} {customer.postcode} {customer.ref}")


def _plain(value):
    if isinstance(value, dt.date):
        return {"date": value.isoformat()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if dataclasses.is_dataclass(value):
        return {f.name: _plain(getattr(value, f.name)) for f in dataclasses.fields(value)}
    return value


def _real(value):
    if isinstance(value, dict) and set(value) == {"date"}:
        return dt.date.fromisoformat(value["date"])
    if isinstance(value, list):
        return [_real(v) for v in value]
    if isinstance(value, dict):
        return {k: _real(v) for k, v in value.items()}
    return value


def dump(desk):
    """Everything in a HireDesk as plain data."""
    return {
        "version": VERSION,
        "items": [_plain(i) for i in desk.catalogue],
        "movements": [_plain(m) for m in desk.ledger],
        "customers": {customer_key(c): _plain(c) for c in desk.customers.values()},
        "bookings": [_plain(b) for b in desk.bookings],
        "invoices": [_plain(i) for i in desk.invoices],
        "payments": [_plain(p) for p in desk.payments],
    }


def upgrade(data):
    """Bring a file of an older version up to date, one version at a time."""
    data = dict(data)
    if data["version"] == 1:
        # version 1 had customers as a list and no payments
        customers = [Customer(**_real(c)) for c in data["customers"]]
        data["customers"] = {customer_key(c): _plain(c) for c in customers}
        data["payments"] = []
        data["version"] = 2
    if data["version"] == 2:
        # version 2 did not know the damage waiver
        data["bookings"] = [{"waiver": False, **b} for b in data["bookings"]]
        data["version"] = 3
    if data["version"] != VERSION:
        raise ValueError(f"cannot read version {data['version']}")
    return data


def load_into(desk, data):
    """Fill an empty HireDesk from plain data."""
    data = upgrade(data)
    for i in data["items"]:
        desk.catalogue.add(Item(**i))
    for m in data["movements"]:
        desk.ledger._post(Movement(**_real(m)))
    for c in data["customers"].values():
        desk.add_customer(Customer(**_real(c)))
    for b in data["bookings"]:
        fields = _real(b)
        fields["log"] = [tuple(entry) for entry in fields["log"]]
        desk.bookings.load(Booking(**fields))
    for i in data["invoices"]:
        fields = _real(i)
        fields["lines"] = [Line(**line) for line in fields["lines"]]
        desk.invoices.load(Invoice(**fields))
    desk.payments.extend(Payment(**_real(p)) for p in data["payments"])
    return desk


def save(desk, path):
    """Write to a new file first, so a crash never leaves half a file behind."""
    path = pathlib.Path(path)
    fresh = path.with_suffix(".new")
    fresh.write_text(json.dumps(dump(desk), indent=1, sort_keys=True), encoding="utf-8")
    os.replace(fresh, path)


def load(desk, path):
    return load_into(desk, json.loads(pathlib.Path(path).read_text(encoding="utf-8")))
