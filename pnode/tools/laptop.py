import re
import socket

import httpx

from .. import config
from .registry import ToolError, tool


def tier_of(cmd: str) -> str:
    rules = config.load("hands.yaml")
    for pat in rules.get("banned", []):
        if re.search(pat, cmd):
            return "banned"
    for pat in rules.get("tier1", []):
        if re.match(pat, cmd.strip()):
            return "tier1"
    for pat in rules.get("tier3", []):
        if re.search(pat, cmd):
            return "tier3"
    return "tier2"


def policy_rule(spec, args):
    if spec.name in ("laptop.exec", "shell.run"):
        t = tier_of(args.get("cmd", ""))
        if t == "banned":
            return "deny"
        if t in ("tier2", "tier3"):
            return "approve"
    return None


async def _call(path: str, payload: dict | None = None, method="POST", timeout=60):
    url = config.get("hands_url")
    token = config.get("hands_token")
    if not url or not token:
        raise ToolError("hands_url or HANDS_TOKEN not set")
    async with httpx.AsyncClient(timeout=timeout) as c:
        r = await c.request(method, f"{url}{path}", json=payload, headers={"Authorization": f"Bearer {token}"})
    if r.status_code >= 400:
        raise ToolError(f"laptop said {r.status_code}: {r.text[:300]}")
    return r.json()


@tool("laptop.status")
async def status():
    return await _call("/status", method="GET", timeout=10)


@tool("laptop.exec")
async def exec_cmd(cmd: str, cwd: str = "~", timeout_s: int = 60):
    return await _call("/exec", {"cmd": cmd, "cwd": cwd, "timeout_s": min(int(timeout_s), 600)}, timeout=min(int(timeout_s), 600) + 10)


@tool("laptop.read_file")
async def read_file(path: str, max_chars: int = 20000):
    return await _call("/read_file", {"path": path, "max_chars": max_chars})


@tool("laptop.write_file")
async def write_file(path: str, content: str):
    return await _call("/write_file", {"path": path, "content": content})


@tool("laptop.list_dir")
async def list_dir(path: str = "~"):
    return await _call("/list_dir", {"path": path})


@tool("laptop.screenshot")
async def screenshot():
    return await _call("/screenshot", {}, timeout=30)


@tool("laptop.open_url")
async def open_url(url: str):
    return await _call("/open_url", {"url": url})


@tool("laptop.input")
async def input_action(action: str, x: int = 0, y: int = 0, text: str = "", keys: str = ""):
    return await _call("/input", {"action": action, "x": x, "y": y, "text": text, "keys": keys})


@tool("laptop.wake")
def wake():
    mac = config.get("laptop_mac")
    if not mac:
        raise ToolError("LAPTOP_MAC not set")
    hexmac = re.sub(r"[^0-9a-fA-F]", "", mac)
    if len(hexmac) != 12:
        raise ToolError("bad MAC address")
    packet = bytes.fromhex("FF" * 6 + hexmac * 16)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.sendto(packet, (config.get("wol_broadcast", "255.255.255.255"), 9))
    s.close()
    return {"sent": True, "note": "works only on the same LAN"}
