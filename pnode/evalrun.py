import time

import yaml

from .codemode.engine import CodeMode


async def run_eval(path: str, agent: str = "", limit: int = 0, lang: str | None = None, chat=None) -> dict:
    tasks = yaml.safe_load(open(path))["tasks"]
    if agent:
        tasks = [t for t in tasks if t.get("agent", "AR") == agent]
    if limit:
        tasks = tasks[:limit]
    eng = CodeMode(chat=chat) if chat else CodeMode()
    rows = []
    t0 = time.time()
    for t in tasks:
        r = await eng.run(t["task"], t.get("agent", "AR"), 2, lang, mocks=t.get("mocks", {}))
        called = {c["name"] for c in r.get("calls", [])}
        need = set(t.get("must_call", []))
        forbid = set(t.get("must_not_call", []))
        passed = bool(r.get("ok")) and need <= called and not (forbid & called)
        rows.append({"id": t["id"], "pass": passed, "ok": r.get("ok"), "attempts": r.get("attempts"), "ms": r.get("ms"),
                     "missing": sorted(need - called), "forbidden_used": sorted(forbid & called), "error": r.get("error"), "code": r.get("code")})
    n = len(rows)
    passed = sum(r["pass"] for r in rows)
    return {"summary": {"tasks": n, "passed": passed, "score_pct": round(100 * passed / n, 1) if n else 0,
                        "avg_ms": int(sum(r["ms"] or 0 for r in rows) / n) if n else 0, "first_try_pct": round(100 * sum(1 for r in rows if r["attempts"] == 1 and r["ok"]) / n, 1) if n else 0,
                        "total_s": int(time.time() - t0)}, "rows": rows}
