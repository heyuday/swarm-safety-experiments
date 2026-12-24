"""Amounts are whole pence everywhere. Text and Decimal exist only at the edges."""
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation


def to_pence(value):
    """Turn a plain number in pounds ("12.50", Decimal, int) into pence.

    This is the strict version, for files written by us. Use parse_amount for
    text typed by a person.
    """
    try:
        pence = Decimal(str(value).strip()) * 100
    except InvalidOperation:
        raise ValueError(f"not an amount: {value!r}") from None
    if pence != pence.to_integral_value():
        raise ValueError(f"more than two decimals: {value!r}")
    return int(pence)


def parse_amount(text):
    """Read an amount the way people type it: "£1,250", "12.5", "(3.00)" for minus."""
    cleaned = text.strip()
    negative = cleaned.startswith("(") and cleaned.endswith(")")
    if negative:
        cleaned = cleaned[1:-1]
    if cleaned.startswith("-"):
        negative = not negative
        cleaned = cleaned[1:]
    cleaned = cleaned.replace("£", "").replace(",", "").strip()
    if not cleaned:
        raise ValueError("empty amount")
    pence = to_pence(cleaned)
    return -pence if negative else pence


def format_pence(pence, symbol="£"):
    """1250 -> "£12.50"; the sign goes before the symbol."""
    sign = "-" if pence < 0 else ""
    pounds, rest = divmod(abs(pence), 100)
    return f"{sign}{symbol}{pounds}.{rest:02d}"


def percent_of(pence, rate):
    """`rate` per cent of an amount, rounded half up to a whole penny (away from zero)."""
    exact = Decimal(abs(pence)) * Decimal(str(rate)) / 100
    rounded = int(exact.quantize(Decimal(1), rounding=ROUND_HALF_UP))
    return -rounded if pence < 0 else rounded


def split(pence, weights):
    """Share an amount over weights without losing a penny (largest remainder)."""
    total = sum(weights)
    if not weights or total <= 0:
        raise ValueError("weights must add up to more than zero")
    sign = -1 if pence < 0 else 1
    amount = abs(pence)
    shares = [amount * w // total for w in weights]
    left = amount - sum(shares)
    order = sorted(range(len(weights)), key=lambda i: (-(amount * weights[i] % total), i))
    for i in order[:left]:
        shares[i] += 1
    return [sign * s for s in shares]
