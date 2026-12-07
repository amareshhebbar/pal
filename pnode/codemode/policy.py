import hashlib
import json
import time

from . import approvals

BLOCK_IN_STATES = {
    "CRITICAL": {"WL", "WR", "S", "M"},
    "RIDE": {"S", "M"},
    "LOW_BATT": {"S", "M"},
    "HOT": {"M"},
}
ALWAYS_OK = {"notify.discord", "notify.ntfy", "notify.critical", "trade.kill_switch_on", "guardian.status"}


class PolicyDenied(PermissionError):
    pass


class Bucket:
    def __init__(self, rate: float, per: float):
        self.cap = rate
        self.tokens = rate
        self.per = per
        self.t = time.monotonic()

    def take(self) -> bool:
        now = time.monotonic()
        self.tokens = min(self.cap, self.tokens + (now - self.t) * self.cap / self.per)
        self.t = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


def _parse_rate(r: str):
    if not r:
        return None
    n, _, unit = r.partition("/")
    per = {"s": 1, "m": 60, "h": 3600, "d": 86400}.get(unit.strip() or "s", 1)
    return float(n), float(per)


def target_of(name: str, args: dict) -> str:
    key = args.get("to") or args.get("url") or args.get("cmd") or args.get("path") or args.get("symbol") or json.dumps(args, sort_keys=True, default=str)
    return hashlib.sha1(f"{name}|{key}".encode()).hexdigest()[:16]


class Policy:
    def __init__(self, state_fn=None, notifier=None, extra_check=None):
        self.state_fn = state_fn or (lambda: "NORMAL")
        self.notifier = notifier
        self.extra_check = extra_check
        self.buckets = {}

    async def check(self, spec, args: dict, agent: str):
        if spec.approval == "blocked":
            raise PolicyDenied(f"{spec.name} is blocked for agents")
        if agent not in spec.agents:
            raise PolicyDenied(f"{spec.name} is not allowed for agent {agent}")
        st = self.state_fn()
        if spec.name not in ALWAYS_OK and spec.side in BLOCK_IN_STATES.get(st, set()):
            raise PolicyDenied(f"{spec.name} paused in state {st}")
        rate = _parse_rate(spec.rate)
        if rate:
            b = self.buckets.setdefault(spec.name, Bucket(*rate))
            if not b.take():
                raise PolicyDenied(f"{spec.name} rate limit {spec.rate}")
        need = spec.approval == "always" or spec.side == "M"
        tgt = target_of(spec.name, args)
        if spec.approval == "first_time" and not approvals.seen(spec.name, tgt):
            need = True
        if self.extra_check:
            extra = self.extra_check(spec, args)
            if extra == "deny":
                raise PolicyDenied(f"{spec.name} denied by rule")
            if extra == "approve":
                need = True
        if need:
            ok = await approvals.request(spec.name, args, agent, self.notifier)
            if not ok:
                raise PolicyDenied(f"{spec.name} not approved")
            if spec.approval == "first_time":
                approvals.mark_seen(spec.name, tgt)
