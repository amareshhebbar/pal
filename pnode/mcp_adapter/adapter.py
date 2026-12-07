import asyncio
import json
import re
from contextlib import AsyncExitStack

import yaml

from .. import config


def _clean(s: str) -> str:
    return re.sub(r"[^a-z0-9_]", "_", s.lower()).strip("_")


def _schema_args(schema: dict) -> dict:
    props = (schema or {}).get("properties", {}) or {}
    return {k: (v.get("type") or "any") if isinstance(v, dict) else "any" for k, v in props.items()}


def _content(res):
    if getattr(res, "structuredContent", None):
        return res.structuredContent
    parts = []
    for c in getattr(res, "content", []) or []:
        t = getattr(c, "text", None)
        if t is not None:
            try:
                parts.append(json.loads(t))
            except Exception:
                parts.append(t)
    if getattr(res, "isError", False):
        raise RuntimeError(str(parts)[:500])
    return parts[0] if len(parts) == 1 else parts


async def _open(stack: AsyncExitStack, srv: dict):
    from mcp import ClientSession
    if srv.get("transport", "stdio") == "stdio":
        from mcp import StdioServerParameters
        from mcp.client.stdio import stdio_client
        params = StdioServerParameters(command=srv["command"], args=srv.get("args", []), env=srv.get("env"))
        streams = await stack.enter_async_context(stdio_client(params))
    else:
        import mcp.client.streamable_http as sh
        fn = getattr(sh, "streamable_http_client", None) or getattr(sh, "streamablehttp_client")
        if srv.get("headers"):
            try:
                import httpx2 as hx
            except Exception:
                import httpx as hx
            try:
                client = hx.AsyncClient(headers=srv["headers"], timeout=60)
                streams = await stack.enter_async_context(fn(srv["url"], http_client=client))
            except TypeError:
                streams = await stack.enter_async_context(fn(srv["url"], headers=srv["headers"]))
        else:
            streams = await stack.enter_async_context(fn(srv["url"]))
    read, write = streams[0], streams[1]
    session = await stack.enter_async_context(ClientSession(read, write))
    await session.initialize()
    return session


class McpPool:
    def __init__(self, servers: dict | None = None):
        self.servers = servers if servers is not None else config.load("mcp.yaml").get("servers", {}) or {}
        self.stack = AsyncExitStack()
        self.sessions = {}
        self.tools = {}
        self.lock = asyncio.Lock()

    async def start(self):
        for name, srv in self.servers.items():
            try:
                s = await asyncio.wait_for(_open(self.stack, srv), timeout=60)
                self.sessions[name] = s
                listed = await s.list_tools()
                inc, exc = set(srv.get("include") or []), set(srv.get("exclude") or [])
                for t in listed.tools:
                    if (inc and t.name not in inc) or t.name in exc:
                        continue
                    self.tools[f"{_clean(name)}.{_clean(t.name)}"] = (name, t, srv)
            except Exception as e:
                print(f"mcp server {name} failed: {e}")
        return self

    async def stop(self):
        try:
            await self.stack.aclose()
        except Exception:
            pass

    def specs(self) -> dict:
        out = {}
        for full, (srv_name, t, srv) in self.tools.items():
            ro = bool(srv.get("read_only"))
            out[full] = {
                "desc": (t.description or t.name).strip().split("\n")[0][:200],
                "args": _schema_args(getattr(t, "inputSchema", None) or {}),
                "returns": "any",
                "side": "R" if ro else "WR",
                "approval": "never" if ro else "first_time",
                "tags": ["mcp", _clean(srv_name)],
                "timeout_s": float(srv.get("timeout_s", 30)),
            }
        return out

    def functions(self) -> dict:
        fns = {}
        for full, (srv_name, t, _) in self.tools.items():
            async def call(_s=srv_name, _t=t.name, **kwargs):
                async with self.lock:
                    res = await self.sessions[_s].call_tool(_t, kwargs)
                return _content(res)
            fns[full] = call
        return fns

    def write_generated(self, path=None):
        path = path or (config.conf_dir() / "tools.generated.yaml")
        path.write_text(yaml.safe_dump({"tools": self.specs()}, sort_keys=True, allow_unicode=True))
        return path


async def sync() -> dict:
    pool = McpPool()
    await pool.start()
    try:
        path = pool.write_generated()
        return {"servers": list(pool.sessions), "tools": len(pool.tools), "file": str(path)}
    finally:
        await pool.stop()
