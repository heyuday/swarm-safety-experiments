"""Customer records: cleaning what was typed in, finding doubles, credit."""
import datetime as dt
import re
from dataclasses import dataclass, replace

from .pricing import TIERS
from .search import tokenise


@dataclass
class Customer:
    ref: str
    name: str
    phone: str = ""
    email: str = ""
    postcode: str = ""
    tier: str = "cash"
    credit_limit: int = 0
    since: dt.date = dt.date(2020, 1, 1)
    on_stop: bool = False

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("a customer needs a name")
        if self.tier not in TIERS:
            raise ValueError(f"unknown tier {self.tier!r}")
        self.name = " ".join(self.name.split())
        self.phone = normalise_phone(self.phone)
        self.email = self.email.strip().lower()
        self.postcode = normalise_postcode(self.postcode)


def normalise_phone(text):
    """Digits only, in the national form: "+44 (0)1632 960 123" -> "01632960123"."""
    digits = re.sub(r"\D", "", text)
    if text.strip().startswith("+44") or digits.startswith("0044"):
        digits = digits.removeprefix("00").removeprefix("44").removeprefix("0")
        digits = "0" + digits
    return digits


def normalise_postcode(text):
    return " ".join(text.upper().split())


def dedupe_key(customer):
    """Two records with the same key are taken to be the same customer."""
    words = [w for w in tokenise(customer.name) if w not in ("ltd", "limited", "plc", "co")]
    return " ".join(sorted(words)), customer.postcode.replace(" ", "")


def find_doubles(customers):
    """Groups of records that look like the same customer, in order of appearance."""
    groups = {}
    for c in customers:
        groups.setdefault(dedupe_key(c), []).append(c)
    return [g for g in groups.values() if len(g) > 1]


def merge(keep, other):
    """Fill the gaps in `keep` from `other`. The better tier and higher limit win."""
    order = list(TIERS)
    return replace(
        keep,
        phone=keep.phone or other.phone,
        email=keep.email or other.email,
        postcode=keep.postcode or other.postcode,
        tier=max(keep.tier, other.tier, key=order.index),
        credit_limit=max(keep.credit_limit, other.credit_limit),
        on_stop=keep.on_stop or other.on_stop,
    )


def may_hire(customer, owed, amount):
    """(allowed, reason). Cash customers pay up front, so only a stop holds them back."""
    if customer.on_stop:
        return False, f"{customer.name} is on stop"
    if customer.tier == "cash":
        return True, ""
    if owed + amount > customer.credit_limit:
        return False, f"{customer.name} would go over the credit limit"
    return True, ""
