import datetime as dt
import random

import pytest

from hiredesk.dates import (
    DAY, add_working_days, bank_holidays, date_range, easter, hire_days, is_working_day, month_key, next_working_day, parse_date, week_label,
)

D = dt.date


@pytest.mark.parametrize("year, day", [(2024, D(2024, 3, 31)), (2025, D(2025, 4, 20)), (2026, D(2026, 4, 5)), (2027, D(2027, 3, 28)), (2038, D(2038, 4, 25))])
def test_easter(year, day):
    assert easter(year) == day


def test_easter_is_always_a_sunday_in_spring():
    for year in range(1900, 2200):
        assert easter(year).weekday() == 6
        assert D(year, 3, 22) <= easter(year) <= D(year, 4, 25)


def test_bank_holidays_2026():
    assert sorted(bank_holidays(2026)) == [D(2026, 1, 1), D(2026, 4, 3), D(2026, 4, 6), D(2026, 5, 4), D(2026, 5, 25), D(2026, 8, 31), D(2026, 12, 25), D(2026, 12, 28)]


def test_there_are_eight_bank_holidays_on_weekdays():
    for year in range(2000, 2150):
        days = bank_holidays(year)
        assert len(days) == 8
        assert all(d.weekday() < 5 and d.year == year for d in days)


def test_working_days_against_a_plain_count():
    rng = random.Random(5)
    for _ in range(1500):
        start, n = D(2020, 1, 1) + DAY * rng.randrange(3000), rng.randrange(1, 120)
        end = add_working_days(start, n)
        assert is_working_day(end)
        assert sum(is_working_day(d) for d in date_range(start + DAY, end)) == n


def test_add_no_working_days():
    assert add_working_days(D(2026, 1, 3), 0) == D(2026, 1, 3)


def test_next_working_day_skips_christmas():
    assert next_working_day(D(2026, 12, 24)) == D(2026, 12, 29)


def test_hire_days():
    assert hire_days(D(2026, 3, 2), D(2026, 3, 2)) == 1
    assert hire_days(D(2026, 3, 2), D(2026, 3, 8)) == 7
    with pytest.raises(ValueError):
        hire_days(D(2026, 3, 2), D(2026, 3, 1))


def test_labels():
    assert week_label(D(2026, 1, 14)) == "2026-W03"
    assert week_label(D(2027, 1, 1)) == "2026-W53"
    assert month_key(D(2026, 4, 9)) == "2026-04"


@pytest.mark.parametrize("text", ["2026-01-03", "03/01/2026", "3.1.2026", " 2026-01-03 "])
def test_parse_date(text):
    assert parse_date(text) == D(2026, 1, 3)


@pytest.mark.parametrize("text", ["", "2026", "31/02/2026", "1/2", "a.b.c", "2026-13-01"])
def test_parse_date_refuses(text):
    with pytest.raises(ValueError, match="not a date"):
        parse_date(text)
