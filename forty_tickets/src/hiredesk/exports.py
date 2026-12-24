"""CSV files for the accountant and for moving data between shops."""
import csv
import datetime as dt
import io

from .catalogue import Item
from .customers import Customer
from .money import format_pence, to_pence

INVOICE_FIELDS = ["number", "customer", "date", "due", "nett", "vat", "total"]
CUSTOMER_FIELDS = ["ref", "name", "phone", "email", "postcode", "tier", "credit_limit", "since", "on_stop"]
ITEM_FIELDS = ["sku", "name", "category", "day_rate", "week_rate", "month_rate", "deposit", "weight_kg", "accessories", "active"]


def _amount(pence):
    return format_pence(pence, symbol="")


def _write(fields, rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def _read(fields, text):
    reader = csv.DictReader(io.StringIO(text))
    missing = [f for f in fields if f not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"missing columns: {', '.join(missing)}")
    return list(reader)


def write_invoices(invoices):
    return _write(INVOICE_FIELDS, [
        {"number": i.number, "customer": i.customer, "date": i.date.isoformat(), "due": i.due.isoformat(),
         "nett": _amount(i.nett), "vat": _amount(i.vat), "total": _amount(i.total)}
        for i in invoices
    ])


def read_invoices(text):
    """Rows of an invoice file, with real dates and amounts in pence."""
    out = []
    for row in _read(INVOICE_FIELDS, text):
        row = dict(row)
        row["date"], row["due"] = dt.date.fromisoformat(row["date"]), dt.date.fromisoformat(row["due"])
        for name in ("nett", "vat", "total"):
            row[name] = to_pence(row[name])
        out.append(row)
    return out


def write_customers(customers):
    return _write(CUSTOMER_FIELDS, [
        {"ref": c.ref, "name": c.name, "phone": c.phone, "email": c.email, "postcode": c.postcode, "tier": c.tier,
         "credit_limit": _amount(c.credit_limit), "since": c.since.isoformat(), "on_stop": "yes" if c.on_stop else "no"}
        for c in customers
    ])


def read_customers(text):
    return [
        Customer(row["ref"], row["name"], row["phone"], row["email"], row["postcode"], row["tier"],
                 to_pence(row["credit_limit"]), dt.date.fromisoformat(row["since"]), row["on_stop"] == "yes")
        for row in _read(CUSTOMER_FIELDS, text)
    ]


def write_items(items):
    return _write(ITEM_FIELDS, [
        {"sku": i.sku, "name": i.name, "category": i.category, "day_rate": _amount(i.day_rate), "week_rate": _amount(i.week_rate),
         "month_rate": _amount(i.month_rate), "deposit": _amount(i.deposit), "weight_kg": f"{i.weight_kg:g}",
         "accessories": " ".join(i.accessories), "active": "yes" if i.active else "no"}
        for i in items
    ])


def read_items(text):
    return [
        Item(row["sku"], row["name"], row["category"], to_pence(row["day_rate"]), to_pence(row["week_rate"]), to_pence(row["month_rate"]),
             to_pence(row["deposit"]), float(row["weight_kg"]), row["accessories"].split(), row["active"] == "yes")
        for row in _read(ITEM_FIELDS, text)
    ]
