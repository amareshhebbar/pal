import httpx

from .. import config
from .registry import ToolError, tool


async def discord(text: str):
    url = config.get("discord_webhook")
    if not url:
        raise ToolError("discord_webhook not set in secrets.env")
    async with httpx.AsyncClient(timeout=10) as c:
        for i in range(0, len(text), 1900):
            r = await c.post(url, json={"content": text[i:i + 1900]})
            r.raise_for_status()
    return {"ok": True}


async def ntfy(text: str, title: str = "Arundhati", priority: int = 3):
    topic = config.get("ntfy_topic")
    if not topic:
        raise ToolError("ntfy_topic not set in secrets.env")
    server = config.get("ntfy_server", "https://ntfy.sh")
    async with httpx.AsyncClient(timeout=10) as c:
        r = await c.post(f"{server}/{topic}", content=text.encode(), headers={"Title": title, "Priority": str(priority)})
        r.raise_for_status()
    return {"ok": True}


@tool("notify.discord")
async def notify_discord(text: str):
    return await discord(text)


@tool("notify.ntfy")
async def notify_ntfy(text: str, title: str = "Arundhati"):
    return await ntfy(text, title)


@tool("notify.critical")
async def notify_critical(text: str):
    sent = []
    for fn in (discord, ntfy):
        try:
            await fn(text)
            sent.append(fn.__name__)
        except Exception:
            continue
    if not sent:
        raise ToolError("no alert channel worked")
    return {"sent": sent}


async def best_effort(text: str):
    for fn in (discord, ntfy):
        try:
            await fn(text)
            return True
        except Exception:
            continue
    return False
