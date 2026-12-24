import pytest

from hiredesk.cli import main
from hiredesk.dates import DAY
from hiredesk.store import save


@pytest.fixture
def shop(make_desk, day, tmp_path):
    desk = make_desk(customers=3)
    desk.ledger.receive(day, "GEN-2", "York", 3)
    desk.customers["C000"].name = "Old Mill"
    desk.customers["C000"].tier, desk.customers["C000"].credit_limit = "trade", 10**7
    b = desk.book("C000", "GEN-2", 1, day, day + 6 * DAY, day)
    desk.collect(b.ref, day)
    desk.pay("C000", 5000, day + DAY)
    save(desk, tmp_path / "shop.json")
    return str(tmp_path / "shop.json")


def test_find(shop, capsys):
    assert main([shop, "find", "gener", "med"]) == 0
    assert capsys.readouterr().out.splitlines()[2].split() == ["GEN-2", "Generator,", "medium", "£67.50", "£202.50"]
    main([shop, "find", "submarine"])
    assert capsys.readouterr().out == "Nothing found.\n"


def test_quote(shop, capsys):
    assert main([shop, "quote", "GEN-2", "02/03/2026", "10/03/2026", "--customer", "C000", "--waiver"]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0] == "1 x Generator, medium, 9 days (1 x week, 2 x day)"
    assert "Hire      £337.50\nDiscount  -£33.75\nWaiver    £36.45\nNett      £340.20\nDeposit   £500.00" in out


def test_statement(shop, capsys):
    main([shop, "statement", "C000"])
    out = capsys.readouterr().out
    assert out.startswith("Statement for Old Mill")
    assert out.rstrip().endswith("Balance: £168.70")


def test_ageing(shop, capsys):
    main([shop, "ageing", "C000", "--today", "2026-04-01"])
    assert capsys.readouterr().out.splitlines()[3].split() == ["1-30", "£168.70"]


def test_utilisation_and_revenue(shop, capsys):
    main([shop, "utilisation", "2026-03-02", "2026-03-08"])
    assert capsys.readouterr().out.splitlines()[2].startswith("GEN-2")
    main([shop, "revenue"])
    assert capsys.readouterr().out.splitlines()[-1].split() == ["Total", "£182.25"]


@pytest.mark.parametrize("what, first", [("items", "sku,name"), ("customers", "ref,name"), ("invoices", "number,customer")])
def test_export(shop, capsys, what, first):
    main([shop, "export", what])
    assert capsys.readouterr().out.startswith(first)


def test_errors_are_short(shop, capsys):
    assert main([shop, "quote", "NOPE", "2026-03-02", "2026-03-03"]) == 1
    assert capsys.readouterr().err == "hiredesk: unknown item NOPE\n"
    assert main([shop + "x", "revenue"]) == 1
