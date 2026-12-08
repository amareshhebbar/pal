import asyncio

import httpx
from fastapi.testclient import TestClient

from pnode.router.app import build_app
from pnode.router.failover import Upstreams
from pnode.router.queue import PriorityJobQueue


def upstream_app(name, fail=False, delay=0.0, log=None):
    async def handler(request: httpx.Request):
        if fail:
            return httpx.Response(500, text="down")
        body = __import__("json").loads(request.content)
        if log is not None:
            log.append((name, body))
        await asyncio.sleep(delay)
        return httpx.Response(200, json={"choices": [{"message": {"role": "assistant", "content": f"from {name}"}}]})
    return handler


def make_upstreams(handlers):
    class Multi(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request):
            return await handlers[request.url.host](request)
    targets = [{"name": "phone", "url": "http://phone", "local": True}, {"name": "cloud", "url": "http://cloud", "local": False}]
    return Upstreams(targets=targets, client=httpx.AsyncClient(transport=Multi()))


def test_chat_local():
    up = make_upstreams({"phone": upstream_app("phone"), "cloud": upstream_app("cloud")})
    with TestClient(build_app(upstreams=up, engine=object(), workers=1)) as c:
        r = c.post("/v1/chat/completions", json={"model": "arundhati", "messages": [{"role": "user", "content": "hi"}]})
        assert r.json()["x_node"] == "phone"


def test_failover_when_phone_down():
    up = make_upstreams({"phone": upstream_app("phone", fail=True), "cloud": upstream_app("cloud")})
    with TestClient(build_app(upstreams=up, engine=object(), workers=1)) as c:
        r = c.post("/v1/chat/completions", json={"model": "x", "messages": []})
        assert r.json()["x_node"] == "cloud"


def test_hot_state_caps_tokens_and_ride_skips_phone():
    from pnode import health
    log = []
    up = make_upstreams({"phone": upstream_app("phone", log=log), "cloud": upstream_app("cloud", log=log)})
    with TestClient(build_app(upstreams=up, engine=object(), workers=1)) as c:
        health._cache.update(t=9e18, v={"state": "HOT"})
        r = c.post("/v1/chat/completions", json={"model": "x", "messages": [], "max_tokens": 2000})
        assert r.json()["x_node"] == "phone" and log[-1][1]["max_tokens"] == 256
        r = c.post("/v1/chat/completions", json={"model": "x", "messages": []}, headers={"X-Priority": "lf"})
        assert r.json()["x_node"] == "cloud"
        health._cache.update(t=9e18, v={"state": "RIDE"})
        r = c.post("/v1/chat/completions", json={"model": "x", "messages": []}, headers={"X-Priority": "trading"})
        assert r.json()["x_node"] == "cloud"


async def test_priority_order_and_aging():
    q = PriorityJobQueue(aging_s=1000)
    await q.put(4, "bg")
    await q.put(2, "chat")
    await q.put(1, "trade")
    assert [(await q.get())[1] for _ in range(3)] == ["trade", "chat", "bg"]
    q2 = PriorityJobQueue(aging_s=0.05)
    await q2.put(4, "old_bg")
    await asyncio.sleep(0.2)
    await q2.put(2, "new_chat")
    assert (await q2.get())[1] == "old_bg"


def test_approvals_endpoints():
    from pnode.codemode import approvals
    aid = approvals.create("laptop.exec", {"cmd": "make"}, "AR")
    up = make_upstreams({"phone": upstream_app("phone"), "cloud": upstream_app("cloud")})
    with TestClient(build_app(upstreams=up, engine=object(), workers=1)) as c:
        assert any(x["id"] == aid for x in c.get("/approvals").json())
        assert c.post(f"/approvals/{aid}/approve").json()["ok"]
    assert approvals.status(aid) == "approved"
