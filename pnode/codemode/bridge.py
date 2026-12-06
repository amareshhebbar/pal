import asyncio
import inspect
import time


class Bridge:
    def __init__(self, specs: dict, registry: dict, policy, agent: str, offered: set, max_calls: int = 50, mocks: dict | None = None):
        self.specs = specs
        self.registry = registry
        self.policy = policy
        self.agent = agent
        self.offered = offered
        self.max_calls = max_calls
        self.mocks = mocks
        self.calls = []

    async def call(self, name: str, args: dict):
        if len(self.calls) >= self.max_calls:
            raise RuntimeError(f"call limit {self.max_calls} reached")
        rec = {"name": name, "args": args, "t0": time.time()}
        self.calls.append(rec)
        try:
            if name not in self.offered:
                raise PermissionError(f"tool {name} was not offered")
            spec = self.specs[name]
            if self.mocks is not None:
                res = self.mocks.get(name, {"ok": True})
                rec.update(ok=True, ms=0)
                return res
            await self.policy.check(spec, args, self.agent)
            fn = self.registry.get(name)
            if fn is None:
                raise RuntimeError(f"tool {name} has no implementation on this node")
            if inspect.iscoroutinefunction(fn):
                res = await asyncio.wait_for(fn(**args), timeout=spec.timeout_s)
            else:
                res = await asyncio.wait_for(asyncio.to_thread(fn, **args), timeout=spec.timeout_s)
            rec.update(ok=True, ms=int((time.time() - rec["t0"]) * 1000))
            return res
        except TypeError as e:
            rec.update(ok=False, error=str(e))
            raise RuntimeError(f"{name}: bad arguments: {e}")
        except asyncio.TimeoutError:
            rec.update(ok=False, error="timeout")
            raise RuntimeError(f"{name}: timeout")
        except Exception as e:
            rec.update(ok=False, error=str(e))
            raise

    async def call_many(self, calls: list):
        return await asyncio.gather(*(self.call(c[0], c[1] or {}) for c in calls))
