import datetime as dt
import random

import pytest

from hiredesk.customers import Customer, dedupe_key, find_doubles, may_hire, merge, normalise_phone, normalise_postcode


@pytest.mark.parametrize("text, phone", [
    ("01632 960 123", "01632960123"), ("+44 (0)1632 960 123", "01632960123"), ("0044 7700 900 456", "07700900456"), ("+44 7700 900456", "07700900456"), ("", ""),
])
def test_phone(text, phone):
    assert normalise_phone(text) == phone


def test_postcode():
    assert normalise_postcode(" yo1   7hh ") == "YO1 7HH"


def test_customer_is_cleaned():
    c = Customer("C1", "  Hill  Top Farm ", "+44 7700 900456", " Office@Example.com ", "yo1 7hh")
    assert (c.name, c.phone, c.email, c.postcode) == ("Hill Top Farm", "07700900456", "office@example.com", "YO1 7HH")


def test_bad_customers():
    with pytest.raises(ValueError, match="needs a name"):
        Customer("C1", "  ")
    with pytest.raises(ValueError, match="unknown tier"):
        Customer("C1", "A", tier="gold")


def test_doubles():
    a = Customer("C1", "Old Mill Joinery Ltd", postcode="YO1 7HH")
    b = Customer("C2", "Joinery, Old Mill", postcode="yo17hh")
    c = Customer("C3", "Old Mill Joinery", postcode="YO2 1AA")
    assert find_doubles([a, b, c]) == [[a, b]]


def test_initials_tell_people_apart():
    rng = random.Random(11)
    letters = "ABCDEFGHJKLMNPRSTW"
    for _ in range(4000):
        x, y = rng.sample(letters, 2)
        surname = rng.choice(["Smith", "Taylor", "Walker", "Hall"])
        one, two = Customer("C1", f"{x} {surname}", postcode="YO1 7HH"), Customer("C2", f"{y} {surname}", postcode="YO1 7HH")
        assert dedupe_key(one) != dedupe_key(two)


def test_merge():
    keep = Customer("C1", "Old Mill", "", "a@example.com", tier="trade", credit_limit=100, since=dt.date(2021, 1, 1))
    other = Customer("C2", "Old Mill Ltd", "01632960123", "b@example.com", tier="cash", credit_limit=500, on_stop=True)
    both = merge(keep, other)
    assert (both.ref, both.phone, both.email, both.tier, both.credit_limit, both.on_stop) == ("C1", "01632960123", "a@example.com", "trade", 500, True)


def test_may_hire():
    assert may_hire(Customer("C1", "Cash"), 0, 10**9) == (True, "")
    trade = Customer("C2", "Trade", tier="trade", credit_limit=1000)
    assert may_hire(trade, 400, 600)[0]
    assert may_hire(trade, 400, 601) == (False, "Trade would go over the credit limit")
    assert may_hire(Customer("C3", "Late", on_stop=True), 0, 1) == (False, "Late is on stop")
