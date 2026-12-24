import random

import pytest

from hiredesk.text import join_names, plural, slugify, table, truncate


@pytest.mark.parametrize("value, slug", [("Bosch GBH 2-26 (SDS+)", "bosch-gbh-2-26-sds"), ("  Café  Père ", "cafe-pere"), ("***", ""), ("a__b", "a-b")])
def test_slugify(value, slug):
    assert slugify(value) == slug


def test_slug_of_a_slug_is_the_same():
    rng = random.Random(6)
    letters = "abcXYZ 0189-_/é&().,"
    for _ in range(60000):
        once = slugify("".join(rng.choice(letters) for _ in range(rng.randrange(20))))
        assert slugify(once) == once


def test_truncate():
    assert truncate("Hammer drill", 20) == "Hammer drill"
    assert truncate("Hammer drill", 8) == "Hammer…"
    assert truncate("Hammer drill", 5) == "Hamm…"
    with pytest.raises(ValueError):
        truncate("x", 0)


@pytest.mark.parametrize("n, word, text", [(1, "day", "1 day"), (3, "day", "3 days"), (2, "box", "2 boxes"), (0, "winch", "0 winches")])
def test_plural(n, word, text):
    assert plural(n, word) == text


def test_join_names():
    assert [join_names("abc"[:n]) for n in range(4)] == ["", "a", "a and b", "a, b and c"]


def test_table():
    text = table(["Item", "Price"], [("Drill", "£18.00"), ("Mixer", "£9.50")], "lr")
    assert text.splitlines() == ["Item    Price", "-----  ------", "Drill  £18.00", "Mixer   £9.50"]


def test_table_without_rows():
    assert table(["A", "Bee"], []) == "A  Bee\n-  ---"


def test_table_checks_row_length():
    with pytest.raises(ValueError, match="row has 1 cells, expected 2"):
        table(["A", "B"], [("x",)])
