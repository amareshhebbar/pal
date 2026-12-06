import importlib

REGISTRY = {}
MODULES = ["timemath", "phone", "guardian_tools", "notify", "memory", "web", "laptop", "market", "ta", "trade", "lf", "meta", "llm_tools"]


class ToolError(RuntimeError):
    pass


def tool(name):
    def deco(fn):
        REGISTRY[name] = fn
        return fn
    return deco


def load_all() -> dict:
    for m in MODULES:
        importlib.import_module(f"pnode.tools.{m}")
    return REGISTRY
