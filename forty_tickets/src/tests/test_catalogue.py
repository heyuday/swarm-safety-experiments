import pytest

from hiredesk.catalogue import Catalogue, Item, UnknownItem


def item(sku="DRL-9", **changes):
    return Item(**({"sku": sku, "name": "Core drill", "category": "Drilling", "day_rate": 3000, "week_rate": 9000, "month_rate": 24000} | changes))


def test_get(goods):
    assert goods.get("MIX-2").name == "Cement mixer, medium"
    with pytest.raises(UnknownItem, match="unknown item NOPE"):
        goods.get("NOPE")


def test_no_doubles(goods):
    with pytest.raises(ValueError, match="already in the catalogue"):
        goods.add(item("MIX-2"))


@pytest.mark.parametrize("changes", [{"sku": "drl-9"}, {"sku": " DRL-9"}, {"sku": ""}, {"day_rate": 0}, {"month_rate": -5}, {"deposit": -1}])
def test_item_is_checked(changes):
    with pytest.raises(ValueError):
        item(**changes)


def test_by_category_sorted_by_name(goods):
    assert [i.sku for i in goods.by_category("Access")] == ["LAD-3", "LAD-2", "LAD-1", "SCF-3", "SCF-2", "SCF-1"]


def test_retired_items_are_hidden_but_kept(goods):
    goods.retire("LAD-1")
    assert "LAD-1" not in [i.sku for i in goods.by_category("Access") + goods.find("ladder")]
    assert goods.get("LAD-1").active is False


def test_categories(goods):
    assert goods.categories()[:3] == ["Access", "Breaking", "Concrete"]


def test_find(goods):
    assert [i.sku for i in goods.find("mixer large")] == ["MIX-3"]
    assert {i.sku for i in goods.find("access tow")} == {"SCF-1", "SCF-2", "SCF-3"}
    assert len(goods.find("drill", limit=2)) == 2


def test_accessories_of_accessories():
    shop = Catalogue([item("A", accessories=["B", "C"]), item("B", accessories=["D"]), item("C", accessories=["A", "D"]), item("D")])
    assert [i.sku for i in shop.accessories_for("A")] == ["B", "C", "D"]
    assert shop.accessories_for("D") == []
