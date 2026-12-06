import re

import httpx

from . import config

PRIORITY_NAMES = {"trading": 1, "chat": 2, "lf": 3, "bg": 4}

_dispatch = None


def set_dispatch(fn):
    global _dispatch
    _dispatch = fn


def strip_think(text: str) -> str:
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()


async def chat(messages, alias="arundhati", max_tokens=512, temperature=0.2, priority=2, no_think=True) -> str:
    msgs = [dict(m) for m in messages]
    if no_think and msgs and msgs[-1]["role"] == "user" and "/no_think" not in msgs[-1]["content"]:
        msgs[-1]["content"] = msgs[-1]["content"] + " /no_think"
    body = {"model": alias, "messages": msgs, "max_tokens": max_tokens, "temperature": temperature}
    if _dispatch is not None:
        data = await _dispatch(body, priority)
    else:
        url = config.get("router_url", "http://127.0.0.1:8000")
        names = {v: k for k, v in PRIORITY_NAMES.items()}
        async with httpx.AsyncClient(timeout=180) as c:
            r = await c.post(f"{url}/v1/chat/completions", json=body, headers={"X-Priority": names.get(priority, "chat")})
            r.raise_for_status()
            data = r.json()
    return strip_think(data["choices"][0]["message"]["content"])
