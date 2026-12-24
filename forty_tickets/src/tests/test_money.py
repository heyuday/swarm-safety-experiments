import random
from decimal import ROUND_HALF_UP, Decimal

import pytest

from hiredesk.money import format_pence, parse_amount, percent_of, split, to_pence


@pytest.mark.parametrize("value, pence", [("12.50", 1250), ("0.05", 5), (7, 700), ("-3.10", -310), (Decimal("1.2"), 120)])
def test_to_pence(value, pence):
    assert to_pence(value) == pence


@pytest.mark.parametrize("value", ["", "abc", "1.234", "£5"])
def test_to_pence_refuses(value):
    with pytest.raises(ValueError):
        to_pence(value)


@pytest.mark.parametrize("text, pence", [("£1,250", 125000), ("12.5", 1250), ("(3.00)", -300), ("-£4", -400), (" 9.99 ", 999)])
def test_parse_amount(text, pence):
    assert parse_amount(text) == pence


@pytest.mark.parametrize("text", ["", "£", "()", "12.505", "ten"])
def test_parse_amount_refuses(text):
    with pytest.raises(ValueError):
        parse_amount(text)


@pytest.mark.parametrize("pence, text", [(0, "£0.00"), (5, "£0.05"), (1250, "£12.50"), (-310, "-£3.10"), (99999, "£999.99")])
def test_format_pence(pence, text):
    assert format_pence(pence) == text


def test_format_pence_without_symbol():
    assert format_pence(-4205, symbol="") == "-42.05"


def test_what_we_print_can_be_typed_back_in():
    for pence in range(-30000, 30000, 7):
        assert parse_amount(format_pence(pence)) == pence


def test_percent_of_matches_plain_decimal():
    rng = random.Random(3)
    for _ in range(60000):
        pence, rate = rng.randrange(500000), rng.choice([5, 10, 12, 17.5, 20, 150])
        exact = (Decimal(pence) * Decimal(str(rate)) / 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
        assert percent_of(pence, rate) == exact
        assert percent_of(-pence, rate) == -exact


def test_split_loses_nothing():
    rng = random.Random(4)
    for _ in range(40000):
        weights = [rng.randrange(50) for _ in range(rng.randrange(1, 9))] + [1]
        amount = rng.randrange(-90000, 90000)
        shares = split(amount, weights)
        assert sum(shares) == amount
        for share, w in zip(shares, weights):
            assert abs(share - amount * w / sum(weights)) < 1


def test_split_needs_weights():
    for weights in ([], [0, 0]):
        with pytest.raises(ValueError):
            split(100, weights)
