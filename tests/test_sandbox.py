import asyncio

import pytest

from pnode.codemode import runtime


class FakeBridge:
    def __init__(self):
        self.calls = []

    async def call(self, name, args):
        self.calls.append(name)
        if name == "x.fail":
            raise RuntimeError("boom")
        if name == "x.slow":
            await asyncio.sleep(0.3)
        return {"name": name, "args": args}

    async def call_many(self, calls):
        return await asyncio.gather(*(self.call(c[0], c[1]) for c in calls))


async def test_python_runs_and_calls_tools():
    b = FakeBridge()
    code = "def run(tools):\n    a = tools.x.ping(v=1)\n    many = tools.all([['x.slow', {}], ['x.slow', {}], ['x.slow', {}]])\n    return {'a': a['args']['v'], 'n': len(many)}"
    r = await runtime.run("python", code, b, 10)
    assert r["ok"], r
    assert r["result"] == {"a": 1, "n": 3}


async def test_parallel_is_parallel():
    b = FakeBridge()
    code = "def run(tools):\n    return len(tools.all([['x.slow', {}]] * 5))"
    import time
    t0 = time.time()
    r = await runtime.run("python", code, b, 10)
    assert r["ok"] and r["result"] == 5
    assert time.time() - t0 < 1.4


async def test_tool_error_catchable():
    code = "def run(tools):\n    try:\n        tools.x.fail()\n    except Exception as e:\n        return 'caught'\n    return 'no'"
    r = await runtime.run("python", code, FakeBridge(), 10)
    assert r["result"] == "caught"


async def test_timeout_kills():
    code = "def run(tools):\n    n = 0\n    while True:\n        n += 1"
    r = await runtime.run("python", code, FakeBridge(), 1.5)
    assert not r["ok"] and ("timeout" in r["error"] or "limit" in r["error"])


async def test_no_builtins_escape():
    code = "def run(tools):\n    return open('/etc/passwd')"
    r = await runtime.run("python", code, FakeBridge(), 5)
    assert not r["ok"] and "NameError" in r["error"]


@pytest.mark.skipif(not runtime.quickjs_available(), reason="quickjs not installed")
async def test_js_runs():
    b = FakeBridge()
    code = "const a = tools.x.ping({v: 2}); const m = tools.all([['x.slow', {}], ['x.slow', {}]]); return {a: a.args.v, n: m.length};"
    r = await runtime.run("js", code, b, 10)
    assert r["ok"], r
    assert r["result"] == {"a": 2, "n": 2}


@pytest.mark.skipif(not runtime.quickjs_available(), reason="quickjs not installed")
async def test_js_error_and_catch():
    code = "try { tools.x.fail({}); } catch (e) { return 'caught ' + e.message; } return 'no';"
    r = await runtime.run("js", code, FakeBridge(), 10)
    assert r["ok"] and r["result"].startswith("caught")


@pytest.mark.skipif(not runtime.quickjs_available(), reason="quickjs not installed")
async def test_js_timeout():
    code = "let i = 0; for (;;) { i++; }"
    r = await runtime.run("js", code, FakeBridge(), 1.5)
    assert not r["ok"]
