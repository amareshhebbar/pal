import os

import httpx

ROUTER = os.environ.get("PN_ROUTER_URL", "http://phone:8000")
TOKEN = os.environ.get("ROUTER_TOKEN", "")


def _h(priority="chat"):
    h = {"X-Priority": priority}
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    return h


async def chat(messages, model="arundhati", max_tokens=512, priority="chat"):
    async with httpx.AsyncClient(timeout=300) as c:
        r = await c.post(f"{ROUTER}/v1/chat/completions", json={"model": model, "messages": messages, "max_tokens": max_tokens}, headers=_h(priority))
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


async def task(text, agent="AR", priority="chat"):
    async with httpx.AsyncClient(timeout=300) as c:
        r = await c.post(f"{ROUTER}/codemode/run", json={"task": text, "agent": agent, "priority": priority}, headers=_h(priority))
        r.raise_for_status()
        return r.json()


async def decide(approval_id, approve=True):
    async with httpx.AsyncClient(timeout=20) as c:
        r = await c.post(f"{ROUTER}/approvals/{approval_id}/{'approve' if approve else 'reject'}", headers=_h())
        return r.json()


async def handle_discord_command(content: str):
    parts = content.strip().split()
    if len(parts) == 2 and parts[0] in ("!approve", "!reject"):
        return await decide(parts[1], parts[0] == "!approve")
    if parts and parts[0] == "!task":
        return await task(content.split(" ", 1)[1] if len(parts) > 1 else "")
    return None
