from dataclasses import dataclass, field

import yaml

from .. import config

SIDES = {"R", "WL", "WR", "C", "S", "M"}
APPROVALS = {"never", "first_time", "always", "blocked"}


@dataclass
class ToolSpec:
    name: str
    desc: str
    args: dict = field(default_factory=dict)
    returns: str = "any"
    side: str = "R"
    approval: str = "never"
    host: str = "any"
    agents: list = field(default_factory=lambda: ["AR", "TR"])
    tags: list = field(default_factory=list)
    timeout_s: float = 15.0
    rate: str = ""
    core: bool = False

    @property
    def ns(self):
        return self.name.split(".", 1)[0]

    @property
    def method(self):
        return self.name.split(".", 1)[1]


class CatalogError(ValueError):
    pass


def parse(raw: dict) -> dict:
    out = {}
    for name, d in (raw or {}).items():
        if name.count(".") != 1:
            raise CatalogError(f"{name}: name must be namespace.method")
        d = d or {}
        if "desc" not in d:
            raise CatalogError(f"{name}: missing desc")
        side = d.get("side", "R")
        appr = d.get("approval", "never")
        if side not in SIDES:
            raise CatalogError(f"{name}: bad side {side}")
        if appr not in APPROVALS:
            raise CatalogError(f"{name}: bad approval {appr}")
        out[name] = ToolSpec(
            name=name,
            desc=str(d["desc"]),
            args=d.get("args") or {},
            returns=str(d.get("returns", "any")),
            side=side,
            approval=appr,
            host=d.get("host", "any"),
            agents=d.get("agents", ["AR", "TR"]),
            tags=d.get("tags", []),
            timeout_s=float(d.get("timeout_s", 15)),
            rate=str(d.get("rate", "")),
            core=bool(d.get("core", False)),
        )
    return out


def load() -> dict:
    specs = {}
    for fname in ("tools.yaml", "tools.generated.yaml"):
        p = config.conf_dir() / fname
        if p.exists():
            raw = yaml.safe_load(p.read_text()) or {}
            specs.update(parse(raw.get("tools", raw)))
    return specs
