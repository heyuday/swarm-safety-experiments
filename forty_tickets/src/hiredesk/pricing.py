"""Rates, the cheapest mix of months, weeks and days, discounts, waiver and late fees."""
from dataclasses import dataclass
from functools import lru_cache

from .money import percent_of

WEEK = 7
MONTH = 28

#: trade tier -> discount in per cent on the hire charge
TIERS = {"cash": 0, "trade": 10, "contract": 17.5}

WAIVER_PERCENT = 12
LATE_FACTOR = 1.5


@dataclass(frozen=True)
class Mix:
    """How a period is charged: whole months, weeks and single days."""

    months: int
    weeks: int
    days: int
    cost: int


@lru_cache(maxsize=4096)
def best_mix(days, day_rate, week_rate, month_rate):
    """The cheapest way to cover `days` days.

    Rounding up is allowed: six days may be charged as one week when that costs
    less. Among equally cheap mixes the one with the longest units wins.
    """
    if days < 1:
        raise ValueError("a hire is at least one day")
    best = None
    for months in range(days // MONTH + 2):
        left = max(0, days - months * MONTH)
        for weeks in range(-(-left // WEEK) + 1):
            single = max(0, left - weeks * WEEK)
            cost = months * month_rate + weeks * week_rate + single * day_rate
            key = (cost, -months, -weeks)
            if best is None or key < best[0]:
                best = key, Mix(months, weeks, single, cost)
    return best[1]


def hire_charge(item, days, qty=1):
    """Charge before discount for `qty` units over `days` days."""
    return qty * best_mix(days, item.day_rate, item.week_rate, item.month_rate).cost


def discount(charge, tier):
    """Discount in pence for a customer's tier."""
    try:
        return percent_of(charge, TIERS[tier])
    except KeyError:
        raise ValueError(f"unknown tier {tier!r}") from None


def damage_waiver(charge):
    """Optional cover for accidental damage, on the charge after discount."""
    return percent_of(charge, WAIVER_PERCENT)


def late_fee(item, days_late, qty=1):
    """Late days are charged at one and a half times the day rate."""
    if days_late <= 0:
        return 0
    return qty * days_late * percent_of(item.day_rate, LATE_FACTOR * 100)


@dataclass(frozen=True)
class Quote:
    sku: str
    qty: int
    days: int
    mix: Mix
    charge: int
    discount: int
    waiver: int
    deposit: int

    @property
    def nett(self):
        """Hire charge after discount, with waiver, before VAT."""
        return self.charge - self.discount + self.waiver


def quote(item, days, qty=1, tier="cash", waiver=False):
    """Price one item for a period."""
    if qty < 1:
        raise ValueError("quantity must be at least 1")
    mix = best_mix(days, item.day_rate, item.week_rate, item.month_rate)
    charge = qty * mix.cost
    off = discount(charge, tier)
    cover = damage_waiver(charge - off) if waiver else 0
    deposit = 0 if tier == "contract" else qty * item.deposit
    return Quote(item.sku, qty, days, mix, charge, off, cover, deposit)


def describe_mix(mix):
    """Text for the counter screen."""
    parts = []
    if mix.months:
        parts.append(f"{mix.months} x month")
    if mix.weeks:
        parts.append(f"{mix.weeks} x week")
    if mix.days:
        parts.append(f"{mix.days} x day")
    return ", ".join(parts)
