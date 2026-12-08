from pnode.codemode import catalog, selector, stubs
from pnode.tools import registry


def test_every_impl_has_spec_and_every_spec_has_impl():
    specs = catalog.load()
    reg = registry.load_all()
    assert not [n for n in reg if n not in specs]
    assert not [n for n, s in specs.items() if n not in reg and s.approval != "blocked"]


def test_bad_catalog_rejected():
    import pytest
    with pytest.raises(catalog.CatalogError):
        catalog.parse({"bad": {"desc": "x"}})
    with pytest.raises(catalog.CatalogError):
        catalog.parse({"a.b": {"desc": "x", "side": "Q"}})


def test_selector_trading_and_blocked():
    specs = catalog.load()
    picked = [s.name for s in selector.select(specs, "check RSI for CRUDEOIL and propose a buy", "TR", 15)]
    assert "ta.rsi" in picked and "trade.propose_order" in picked
    assert "trade.place_order" not in picked
    ar = [s.name for s in selector.select(specs, "propose a buy order", "AR", 15)]
    assert "trade.propose_order" not in ar


def test_stub_prompt_small():
    specs = catalog.load()
    picked = selector.select(specs, "battery temperature discord", "AR", 20)
    p = stubs.system_prompt(picked, "python")
    assert "tools.phone.battery" in p and len(p) < 6000
