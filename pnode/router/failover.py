import time

import httpx

from .. import config, health


class Upstreams:
    def __init__(self, targets=None, client: httpx.AsyncClient | None = None):
        cfg = config.load("failover.yaml")
        self.targets = targets or cfg.get("targets", [{"name": "phone", "url": "http://127.0.0.1:8080", "local": True}])
        self.timeout = float(cfg.get("request_timeout_s", 180))
        self.client = client or httpx.AsyncClient(timeout=self.timeout)
        self.down_until = {}
        self.stats = {t["name"]: {"ok": 0, "fail": 0, "ms": 0} for t in self.targets}

    def plan(self, priority: int, state_name: str):
        out = []
        for t in self.targets:
            if self.down_until.get(t["name"], 0) > time.time():
                continue
            if t.get("local"):
                ok, cap = health.admits(priority, state_name)
                if not ok:
                    continue
                out.append((t, cap))
            else:
                out.append((t, 4096))
        return out

    async def send(self, body: dict, priority: int, state_name: str | None = None) -> dict:
        state_name = state_name or health.state().get("state", "NORMAL")
        errors = []
        for t, cap in self.plan(priority, state_name):
            b = dict(body)
            if t.get("local"):
                b["max_tokens"] = min(int(b.get("max_tokens") or cap), cap)
            b["stream"] = False
            t0 = time.time()
            try:
                r = await self.client.post(f"{t['url']}/v1/chat/completions", json=b, headers=t.get("headers") or {})
                if r.status_code >= 500:
                    raise RuntimeError(f"{r.status_code} {r.text[:200]}")
                r.raise_for_status()
                data = r.json()
                self.stats[t["name"]]["ok"] += 1
                self.stats[t["name"]]["ms"] = int((time.time() - t0) * 1000)
                data.setdefault("x_node", t["name"])
                return data
            except Exception as e:
                self.stats[t["name"]]["fail"] += 1
                self.down_until[t["name"]] = time.time() + 20
                errors.append(f"{t['name']}: {e}")
        raise RuntimeError("no upstream available: " + "; ".join(errors) if errors else f"no upstream admits priority {priority} in state {state_name}")
