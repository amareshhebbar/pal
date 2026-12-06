import asyncio
import itertools
import time


class PriorityJobQueue:
    def __init__(self, aging_s: float = 300):
        self.items = []
        self.cond = asyncio.Condition()
        self.seq = itertools.count()
        self.aging_s = aging_s

    def _eff(self, item):
        prio, t0, seq, _ = item
        boost = int((time.monotonic() - t0) // self.aging_s)
        return (max(1, prio - boost), t0, seq)

    async def put(self, priority: int, payload):
        async with self.cond:
            self.items.append((priority, time.monotonic(), next(self.seq), payload))
            self.cond.notify()

    async def get(self):
        async with self.cond:
            while not self.items:
                await self.cond.wait()
            best = min(self.items, key=self._eff)
            self.items.remove(best)
            return best[0], best[3]

    def qsize(self) -> int:
        return len(self.items)

    def by_priority(self) -> dict:
        out = {}
        for p, *_ in self.items:
            out[p] = out.get(p, 0) + 1
        return out
