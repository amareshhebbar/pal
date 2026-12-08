from conftest import fake_chat
from pnode.codemode.engine import CodeMode
from pnode.tools import registry


def fake_registry():
    reg = dict(registry.load_all())
    sent = []
    reg["phone.battery"] = lambda: {"percentage": 80, "temperature": 41.0, "plugged": "PLUGGED_AC"}

    async def discord(text):
        sent.append(text)
        return {"ok": True}
    reg["notify.discord"] = discord
    return reg, sent


GOOD = "```python\ndef run(tools):\n    b = tools.phone.battery()\n    if b['temperature'] > 40:\n        tools.notify.discord(text='hot ' + str(b['temperature']))\n    return {'temp': b['temperature']}\n```"
BAD_IMPORT = "```python\nimport os\ndef run(tools):\n    return 1\n```"
BAD_RUNTIME = "```python\ndef run(tools):\n    b = tools.phone.battery()\n    return b['missing_key']\n```"


async def test_engine_happy_path():
    reg, sent = fake_registry()
    eng = CodeMode(registry=reg, chat=fake_chat([GOOD]))
    r = await eng.run("check phone battery temperature and send discord if hot", "AR", lang="python")
    assert r["ok"], r
    assert r["result"] == {"temp": 41.0}
    assert sent and "hot" in sent[0]
    assert [c["name"] for c in r["calls"]] == ["phone.battery", "notify.discord"]


async def test_engine_repairs_validation():
    reg, _ = fake_registry()
    chat = fake_chat([BAD_IMPORT, GOOD])
    eng = CodeMode(registry=reg, chat=chat)
    r = await eng.run("check phone battery temperature and send discord if hot", "AR", lang="python")
    assert r["ok"] and r["attempts"] == 2
    assert "rejected" in chat.calls[1]["messages"][-1]["content"]


async def test_engine_repairs_runtime():
    reg, _ = fake_registry()
    eng = CodeMode(registry=reg, chat=fake_chat([BAD_RUNTIME, GOOD]))
    r = await eng.run("check phone battery temperature and send discord if hot", "AR", lang="python")
    assert r["ok"] and r["attempts"] == 2


async def test_engine_gives_up():
    reg, _ = fake_registry()
    eng = CodeMode(registry=reg, chat=fake_chat([BAD_IMPORT, BAD_IMPORT]))
    r = await eng.run("check phone battery", "AR", lang="python")
    assert not r["ok"] and "validation" in r["error"]


async def test_engine_js():
    from pnode.codemode import runtime
    import pytest
    if not runtime.quickjs_available():
        pytest.skip("no quickjs")
    reg, sent = fake_registry()
    js = "```js\nconst b = tools.phone.battery();\nif (b.temperature > 40) tools.notify.discord({text: 'hot'});\nreturn {temp: b.temperature};\n```"
    eng = CodeMode(registry=reg, chat=fake_chat([js]))
    r = await eng.run("check phone battery temperature and send discord if hot", "AR", lang="js")
    assert r["ok"], r
    assert r["result"] == {"temp": 41.0} and sent == ["hot"]


async def test_trader_cannot_place_orders():
    reg, _ = fake_registry()
    code = "```python\ndef run(tools):\n    return tools.call('trade.place_order', {'symbol': 'X'})\n```"
    eng = CodeMode(registry=reg, chat=fake_chat([code, code]))
    r = await eng.run("place a real order for crude", "TR", lang="python")
    assert not r["ok"]


async def test_eval_runner_with_fake_model(tmp_path):
    from pnode.evalrun import run_eval
    from pnode import config
    path = config.ROOT / "evals" / "codemode_eval.yaml"
    reply = "```python\ndef run(tools):\n    return tools.phone.battery()\n```"
    rep = await run_eval(str(path), "AR", 2, "python", chat=fake_chat([reply] * 10))
    assert rep["summary"]["tasks"] == 2
    assert rep["rows"][0]["pass"]
