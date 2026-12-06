import asyncio
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from .. import config, health, llm
from ..codemode import approvals, audit
from ..codemode.engine import CodeMode
from ..tools import laptop, notify
from ..trader import store
from .failover import Upstreams
from .queue import PriorityJobQueue

PRIO = {"trading": 1, "chat": 2, "lf": 3, "bg": 4}


def build_app(upstreams: Upstreams | None = None, engine: CodeMode | None = None, workers: int | None = None, mcp_pool=None) -> FastAPI:
    state = {"q": PriorityJobQueue(), "up": upstreams, "engine": engine, "tasks": [], "started": time.time(), "mcp": mcp_pool}

    async def worker():
        while True:
            prio, (body, fut) = await state["q"].get()
            if fut.cancelled():
                continue
            try:
                fut.set_result(await state["up"].send(body, prio))
            except Exception as e:
                if not fut.done():
                    fut.set_exception(e)

    async def dispatch(body: dict, priority: int):
        fut = asyncio.get_running_loop().create_future()
        await state["q"].put(priority, (body, fut))
        return await fut

    @asynccontextmanager
    async def lifespan(app):
        state["up"] = state["up"] or Upstreams()
        llm.set_dispatch(dispatch)
        if state["engine"] is None:
            registry = None
            if state["mcp"] is None and config.load("mcp.yaml").get("servers"):
                from ..mcp_adapter.adapter import McpPool
                state["mcp"] = McpPool()
                try:
                    await state["mcp"].start()
                except Exception:
                    state["mcp"] = None
            from ..tools import registry as reg
            registry = dict(reg.load_all())
            if state["mcp"]:
                registry.update(state["mcp"].functions())
            state["engine"] = CodeMode(registry=registry, notifier=notify.best_effort, extra_check=laptop.policy_rule)
        for _ in range(int(workers or config.get("workers", 2))):
            state["tasks"].append(asyncio.create_task(worker()))
        yield
        for t in state["tasks"]:
            t.cancel()
        if state["mcp"]:
            await state["mcp"].stop()
        llm.set_dispatch(None)

    app = FastAPI(title="Arundhati phone node", lifespan=lifespan)
    app.state.pn = state

    def auth(request: Request):
        tok = config.get("router_token")
        if not tok:
            return
        host = request.client.host if request.client else ""
        if host in ("127.0.0.1", "::1", "testclient"):
            return
        if request.headers.get("authorization", "") != f"Bearer {tok}":
            raise HTTPException(401, "bad token")

    @app.get("/health")
    async def health_ep():
        return {"ok": True, "node": config.get("node", "phone"), "uptime_s": int(time.time() - state["started"]), "state": health.state().get("state"),
                "queue": state["q"].qsize(), "queue_by_priority": state["q"].by_priority(), "upstreams": state["up"].stats if state["up"] else {}}

    @app.get("/v1/models", dependencies=[Depends(auth)])
    async def models():
        return {"object": "list", "data": [{"id": a, "object": "model"} for a in ("arundhati", "trader", "coder", "embed")]}

    @app.post("/v1/chat/completions", dependencies=[Depends(auth)])
    async def chat(request: Request):
        body = await request.json()
        prio = PRIO.get(request.headers.get("x-priority", "chat"), 2)
        try:
            return await dispatch(body, prio)
        except Exception as e:
            return JSONResponse({"error": {"message": str(e)}}, status_code=503)

    @app.post("/codemode/run", dependencies=[Depends(auth)])
    async def codemode_run(request: Request):
        b = await request.json()
        if not b.get("task"):
            raise HTTPException(400, "task required")
        prio = PRIO.get(b.get("priority", "chat"), 2)
        return await state["engine"].run(b["task"], b.get("agent", "AR"), prio, b.get("lang"), b.get("mocks"), b.get("extra_tools"))

    @app.get("/codemode/runs", dependencies=[Depends(auth)])
    async def runs(n: int = 20):
        return audit.recent(n)

    @app.get("/approvals", dependencies=[Depends(auth)])
    async def approvals_list():
        return approvals.pending()

    @app.post("/approvals/{aid}/{decision}", dependencies=[Depends(auth)])
    async def approvals_decide(aid: str, decision: str):
        if decision not in ("approve", "reject"):
            raise HTTPException(400, "approve or reject")
        return {"ok": approvals.decide(aid, decision == "approve")}

    @app.post("/gateway/proposals", dependencies=[Depends(auth)])
    async def gateway(request: Request):
        b = await request.json()
        if b.get("mode", "paper") != "paper":
            await notify.best_effort(f"LIVE proposal received {b}. Live placement is not wired here. Use the Tradewise Go risk engine.")
            return JSONResponse({"accepted": False, "reason": "live placement not wired on this gateway"}, status_code=409)
        con = store.db()
        con.execute("INSERT INTO paper_trades(proposal_id,ts,symbol,side,qty,price) VALUES(?,?,?,?,?,?)", (b.get("id"), time.time(), b["symbol"], b["side"], int(b["qty"]), b.get("price")))
        con.commit()
        con.close()
        return {"accepted": True, "mode": "paper"}

    return app


def main():
    import uvicorn
    uvicorn.run(build_app(), host=config.get("router_host", "0.0.0.0"), port=int(config.get("router_port", 8000)), log_level="info")
