import time

from .. import config
from ..codemode import catalog, selector
from . import notify
from .registry import REGISTRY, tool


@tool("meta.tools_search")
def tools_search(need: str, k: int = 8):
    specs = catalog.load()
    picked = selector.select(specs, need, "AR", k, set(REGISTRY))
    return [{"name": s.name, "desc": s.desc, "args": s.args} for s in picked if not s.core]


@tool("meta.ask_owner")
async def ask_owner(question: str):
    await notify.best_effort(f"Question from Arundhati: {question}")
    return {"sent": True, "note": "answer will come in a later message"}


@tool("meta.log")
def log(text: str):
    with open(config.data_dir() / "agent_notes.log", "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {text}\n")
    return {"ok": True}
