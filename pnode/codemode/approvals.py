import asyncio
import json
import os
import time
import uuid

from .. import config

_SCHEMA = """CREATE TABLE IF NOT EXISTS approvals(
 id TEXT PRIMARY KEY, ts REAL, tool TEXT, args TEXT, agent TEXT, status TEXT, decided_ts REAL);
CREATE TABLE IF NOT EXISTS approvals_seen(tool TEXT, target TEXT, PRIMARY KEY(tool, target));"""


def _db():
    con = config.db()
    con.executescript(_SCHEMA)
    return con


def seen(tool: str, target: str) -> bool:
    con = _db()
    r = con.execute("SELECT 1 FROM approvals_seen WHERE tool=? AND target=?", (tool, target)).fetchone()
    con.close()
    return r is not None


def mark_seen(tool: str, target: str):
    con = _db()
    con.execute("INSERT OR IGNORE INTO approvals_seen VALUES(?,?)", (tool, target))
    con.commit()
    con.close()


def create(tool: str, args: dict, agent: str) -> str:
    aid = uuid.uuid4().hex[:8]
    con = _db()
    con.execute("INSERT INTO approvals VALUES(?,?,?,?,?,?,?)", (aid, time.time(), tool, json.dumps(args, default=str), agent, "pending", None))
    con.commit()
    con.close()
    return aid


def decide(aid: str, approve: bool) -> bool:
    con = _db()
    cur = con.execute("UPDATE approvals SET status=?, decided_ts=? WHERE id=? AND status='pending'", ("approved" if approve else "rejected", time.time(), aid))
    con.commit()
    con.close()
    return cur.rowcount == 1


def status(aid: str) -> str:
    con = _db()
    r = con.execute("SELECT status FROM approvals WHERE id=?", (aid,)).fetchone()
    con.close()
    return r["status"] if r else "missing"


def pending() -> list:
    con = _db()
    rows = [dict(r) for r in con.execute("SELECT * FROM approvals WHERE status='pending' ORDER BY ts DESC")]
    con.close()
    return rows


async def request(tool: str, args: dict, agent: str, notifier=None, timeout_s: float | None = None) -> bool:
    if os.environ.get("PN_TEST_AUTO_APPROVE") in ("1", "0"):
        return os.environ["PN_TEST_AUTO_APPROVE"] == "1"
    aid = create(tool, args, agent)
    timeout_s = timeout_s or float(config.get("approval_timeout_s", 300))
    router = config.get("public_router_url", "http://phone:8000")
    text = (f"Approval needed [{aid}] {agent} wants {tool}\nargs: {json.dumps(args, default=str)[:900]}\n"
            f"approve: curl -X POST {router}/approvals/{aid}/approve\nreject: curl -X POST {router}/approvals/{aid}/reject\n"
            f"or in Discord: !approve {aid} / !reject {aid}")
    if notifier:
        try:
            await notifier(text)
        except Exception:
            pass
    end = time.time() + timeout_s
    while time.time() < end:
        st = status(aid)
        if st != "pending":
            return st == "approved"
        await asyncio.sleep(1.5)
    decide(aid, False)
    return False
