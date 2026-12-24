"""Working days, hire periods and the labels we use for weeks and months."""
import datetime as dt
from functools import lru_cache

DAY = dt.timedelta(days=1)


def easter(year):
    """Easter Sunday, Gregorian calendar (anonymous algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    length = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * length) // 451
    month, day = divmod(h + length - 7 * m + 114, 31)
    return dt.date(year, month, day + 1)


def _monday_on_or_after(d):
    return d + DAY * ((7 - d.weekday()) % 7)


def _last_monday(year, month):
    last = dt.date(year + month // 12, month % 12 + 1, 1) - DAY
    return last - DAY * last.weekday()


@lru_cache(maxsize=None)
def bank_holidays(year):
    """Bank holidays in England, with substitute days when one falls at a weekend."""
    days = {easter(year) - 2 * DAY, easter(year) + DAY}
    days.add(_monday_on_or_after(dt.date(year, 5, 1)))
    days.add(_last_monday(year, 5))
    days.add(_last_monday(year, 8))
    new_year = dt.date(year, 1, 1)
    days.add(_monday_on_or_after(new_year) if new_year.weekday() >= 5 else new_year)
    for d in (dt.date(year, 12, 25), dt.date(year, 12, 26)):
        while d.weekday() >= 5 or d in days:
            d += DAY
        days.add(d)
    return frozenset(days)


def is_working_day(d):
    """Monday to Friday and not a bank holiday."""
    return d.weekday() < 5 and d not in bank_holidays(d.year)


def next_working_day(d):
    """The first working day after `d`."""
    d += DAY
    while not is_working_day(d):
        d += DAY
    return d


def add_working_days(d, n):
    """Move forward by `n` working days. With n = 0 the date is returned unchanged."""
    for _ in range(n):
        d = next_working_day(d)
    return d


def date_range(start, end):
    """Every day from start up to and including end."""
    d = start
    while d <= end:
        yield d
        d += DAY


def hire_days(start, end):
    """Days charged for a hire. Collection and return day both count; same day is one."""
    if end < start:
        raise ValueError(f"return date {end} is before collection date {start}")
    return (end - start).days + 1


def week_label(d):
    """ISO week of a date, "2026-W03"."""
    year, week, _ = d.isocalendar()
    return f"{year}-W{week:02d}"


def month_key(d):
    return f"{d.year}-{d.month:02d}"


def parse_date(text):
    """Read "2026-01-03", "03/01/2026" (day first) or "3.1.2026"."""
    text = text.strip()
    for sep in ("/", "."):
        if text.count(sep) == 2:
            day, month, year = text.split(sep)
            try:
                return dt.date(int(year), int(month), int(day))
            except ValueError:
                raise ValueError(f"not a date: {text!r}") from None
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"not a date: {text!r}") from None
