import httpx

from .. import config, health
from .registry import ToolError, tool


@tool("guardian.status")
def status():
    return health.state()


@tool("guardian.set_mode")
def set_mode(mode: str):
    if mode not in ("ride", "dock", "auto"):
        raise ToolError("mode must be ride, dock or auto")
    url = config.get("guardian_url", "http://127.0.0.1:7700")
    return httpx.post(f"{url}/mode", params={"set": mode}, timeout=3).json()


@tool("guardian.node_list")
def node_list():
    out = []
    for t in config.load("failover.yaml").get("targets", []):
        try:
            r = httpx.get(f"{t['url']}/health", timeout=2)
            ok = r.status_code == 200
        except Exception:
            ok = False
        out.append({"name": t["name"], "url": t["url"], "up": ok})
    return out
