import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("PN_DATA", str(tmp_path / "data"))
    monkeypatch.setenv("PN_TEST_AUTO_APPROVE", "1")
    monkeypatch.setenv("PN_CONF", str(ROOT / "config"))
    from pnode import health
    health._cache.update(t=9e18, v={"state": "NORMAL"})
    yield
    health._cache.update(t=0.0, v=None)


def fake_chat(replies):
    calls = []
    it = iter(replies)
    async def chat(messages, **kw):
        calls.append({"messages": messages, **kw})
        try:
            return next(it)
        except StopIteration:
            return replies[-1] if replies else "```python\ndef run(tools):\n    return {'ok': True}\n```"
    chat.calls = calls
    return chat