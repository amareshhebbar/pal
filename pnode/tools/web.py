import html
import re

import httpx

from .. import config
from .registry import ToolError, tool

UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) ArundhatiNode/0.1"}


def html_to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript|svg|head).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>", "\n", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    raw = re.sub(r"[ \t]+", " ", raw)
    return re.sub(r"\n\s*\n+", "\n", raw).strip()


@tool("web.fetch")
async def fetch(url: str, max_chars: int = 6000):
    if not url.startswith(("http://", "https://")):
        raise ToolError("url must start with http or https")
    async with httpx.AsyncClient(timeout=20, follow_redirects=True, headers=UA) as c:
        r = await c.get(url)
    text = html_to_text(r.text) if "html" in r.headers.get("content-type", "") else r.text
    title = re.search(r"(?is)<title>(.*?)</title>", r.text)
    return {"status": r.status_code, "title": html.unescape(title.group(1).strip()) if title else "", "text": text[:max_chars]}


@tool("web.fetch_json")
async def fetch_json(url: str):
    async with httpx.AsyncClient(timeout=20, follow_redirects=True, headers=UA) as c:
        r = await c.get(url)
    r.raise_for_status()
    return r.json()


@tool("web.check_url")
async def check_url(url: str):
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True, headers=UA) as c:
            r = await c.get(url)
        return {"url": url, "status": r.status_code, "alive": r.status_code < 400}
    except Exception as e:
        return {"url": url, "status": 0, "alive": False, "error": str(e)}


@tool("web.search")
async def search(query: str, k: int = 5):
    base = config.get("searxng_url")
    if base:
        async with httpx.AsyncClient(timeout=20, headers=UA) as c:
            r = await c.get(f"{base}/search", params={"q": query, "format": "json"})
        r.raise_for_status()
        return [{"title": x.get("title"), "url": x.get("url"), "snippet": (x.get("content") or "")[:300]} for x in r.json().get("results", [])[:k]]
    async with httpx.AsyncClient(timeout=20, headers=UA, follow_redirects=True) as c:
        r = await c.post("https://html.duckduckgo.com/html/", data={"q": query})
    out = []
    for m in re.finditer(r'(?s)<a rel="nofollow" class="result__a" href="(.*?)">(.*?)</a>.*?class="result__snippet"[^>]*>(.*?)</a>', r.text):
        out.append({"title": html_to_text(m.group(2)), "url": html.unescape(m.group(1)), "snippet": html_to_text(m.group(3))[:300]})
        if len(out) >= k:
            break
    return out
