import json
import time

import httpx

from . import config

ADMISSION_DEFAULT = {
    "NORMAL": {"priorities": [1, 2, 3, 4], "max_tokens": 4096},
    "WARM": {"priorities": [1, 2], "max_tokens": 1024},
    "HOT": {"priorities": [1, 2], "max_tokens": 256},
    "CRITICAL": {"priorities": [], "max_tokens": 0},
    "RIDE": {"priorities": [], "max_tokens": 0},
    "LOW_BATT": {"priorities": [], "max_tokens": 0},
    "OVERCHARGE": {"priorities": [1, 2, 3, 4], "max_tokens": 4096},
}

_cache = {"t": 0.0, "v": None}


def state() -> dict:
    now = time.time()
    if _cache["v"] and now - _cache["t"] < 2:
        return _cache["v"]
    v = None
    url = config.get("guardian_url", "http://127.0.0.1:7700")
    try:
        v = httpx.get(f"{url}/status", timeout=1.0).json()
    except Exception:
        f = config.data_dir() / "guardian_state.json"
        if f.exists():
            try:
                v = json.loads(f.read_text())
            except Exception:
                v = None
    if not v:
        v = {"state": "NORMAL", "source": "default"}
    _cache.update(t=now, v=v)
    return v


def admission(state_name: str) -> dict:
    table = config.get("admission") or ADMISSION_DEFAULT
    return table.get(state_name, ADMISSION_DEFAULT.get(state_name, ADMISSION_DEFAULT["NORMAL"]))


def admits(priority: int, state_name: str | None = None) -> tuple[bool, int]:
    s = state_name or state().get("state", "NORMAL")
    a = admission(s)
    return priority in a["priorities"], int(a["max_tokens"])
