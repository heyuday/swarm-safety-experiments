"""Figures for the Monday meeting."""
from collections import defaultdict

from .dates import date_range, month_key
from .money import format_pence
from .text import table


def utilisation(catalogue, ledger, calendar, start, end):
    """sku -> share of unit-days that were hired out (0.0 to 1.0) for every active item.

    Items we do not own any of yet are listed with 0.0.
    """
    days = list(date_range(start, end))
    out = {}
    for item in catalogue:
        if not item.active:
            continue
        owned = ledger.level(item.sku) * len(days)
        used = sum(calendar.out_on(item.sku, d) for d in days)
        out[item.sku] = used / owned if owned else 0.0
    return out


def revenue_by_month(invoices):
    """month -> revenue before VAT, credit notes taken off, oldest month first."""
    totals = defaultdict(int)
    for invoice in invoices:
        totals[month_key(invoice.date)] += invoice.nett
    return dict(sorted(totals.items()))


def revenue_by_category(bookings, catalogue, charge):
    """category -> hire charges of bookings that went out. `charge` is a function booking -> pence."""
    totals = defaultdict(int)
    for b in bookings:
        if b.status in ("out", "returned"):
            totals[catalogue.get(b.sku).category] += charge(b)
    return dict(sorted(totals.items(), key=lambda kv: (-kv[1], kv[0])))


def top_items(bookings, n=10):
    """The most hired items as (sku, number of bookings)."""
    counts = defaultdict(int)
    for b in bookings:
        if b.status != "cancelled":
            counts[b.sku] += 1
    return sorted(counts.items(), key=lambda kv: -kv[1])[:n]


def utilisation_text(catalogue, shares):
    """Utilisation as a table, busiest first."""
    rows = [(sku, catalogue.get(sku).name, f"{share:.0%}") for sku, share in sorted(shares.items(), key=lambda kv: (-kv[1], kv[0]))]
    return table(["SKU", "Item", "Used"], rows, "llr")


def revenue_text(by_month):
    rows = [(month, format_pence(amount)) for month, amount in by_month.items()]
    rows.append(("Total", format_pence(sum(by_month.values()))))
    return table(["Month", "Revenue"], rows, "lr")
