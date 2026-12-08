import pytest

from pnode.tools import memory, timemath
from pnode.tools.registry import ToolError


def test_math_eval_safe():
    assert timemath.math_eval("45000*0.18")["value"] == pytest.approx(8100)
    with pytest.raises(ToolError):
        timemath.math_eval("__import__('os')")
    with pytest.raises(ToolError):
        timemath.math_eval("9**999999")


def test_time_parse():
    assert "T" in timemath.parse("in 30 minutes")["iso"]
    assert timemath.parse("2026-12-07 09:30")["iso"].startswith("2026-12-07T09:30")


def test_position_size():
    r = timemath.position_size(200000, 1, 5400, 5370, 100)
    assert r["qty"] == 0
    r = timemath.position_size(2000000, 1, 5400, 5370, 100)
    assert r["lots"] == 6


def test_memory_roundtrip():
    i = memory.add("bike service due 20 December")["id"]
    memory.add("crude oil lot size is 100")
    hits = memory.search("bike service")
    assert hits and hits[0]["id"] == i
    memory.forget(i)
    assert not [h for h in memory.search("bike") if h["id"] == i]
    memory.vars_set("mode", {"x": 1})
    assert memory.vars_get("mode") == {"x": 1}


def test_redact():
    assert "[phone]" in timemath.redact("call 9876543210")["text"]
