import httpx

from .. import config
from .registry import ToolError, tool


async def _lf(method, path, payload=None, timeout=30):
    base = config.get("lf_url")
    if not base:
        raise ToolError("LF_URL not set. layerFourth service API comes with its upgrade plan phase L2")
    async with httpx.AsyncClient(timeout=timeout) as c:
        r = await c.request(method, f"{base}{path}", json=payload, headers={"Authorization": f"Bearer {config.get('lf_token', '')}"})
    if r.status_code >= 400:
        raise ToolError(f"layerFourth {r.status_code}: {r.text[:200]}")
    return r.json()


@tool("lf.search")
async def search(goal: str, max_pages: int = 5, schema: dict | None = None):
    return await _lf("POST", "/jobs", {"goal": goal, "max_pages": max_pages, "schema": schema, "priority": 3})


@tool("lf.job_status")
async def job_status(id: str):
    return await _lf("GET", f"/jobs/{id}")


@tool("lf.ask")
async def ask(question: str):
    return await _lf("POST", "/ask", {"question": question}, timeout=120)
