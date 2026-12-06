import os
import sqlite3
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(os.environ.get("PN_ROOT", Path(__file__).resolve().parent.parent))


def conf_dir() -> Path:
    return Path(os.environ.get("PN_CONF", ROOT / "config"))


def data_dir() -> Path:
    p = Path(os.environ.get("PN_DATA", ROOT / "data"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def _clean(v):
    if isinstance(v, str):
        return "" if v.startswith("${") else v
    if isinstance(v, dict):
        return {k: _clean(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_clean(x) for x in v]
    return v


@lru_cache(maxsize=64)
def _load_cached(path: str, mtime: float):
    text = Path(path).read_text()
    return _clean(yaml.safe_load(os.path.expandvars(text)) or {})


def load(name: str) -> dict:
    p = conf_dir() / name
    if not p.exists():
        return {}
    return _load_cached(str(p), p.stat().st_mtime)


def node() -> dict:
    return load("node.yaml")


def get(key: str, default=None):
    cur = node()
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return default if cur in ("", None) else cur


def db(name: str = "pnode.db") -> sqlite3.Connection:
    con = sqlite3.connect(data_dir() / name, timeout=10, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    return con
