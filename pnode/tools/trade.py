import json
import time

import httpx

from .. import config
from ..trader import store
from .registry import ToolError, tool


def kill_switch() -> bool:
    return bool(store.flag("kill_switch"))


@tool("trade.propose_order")
async def propose_order(symbol: str, side: str, qty: int, reason: str, price: float | None = None, sl: float | None = None, target: float | None = None):
    side = side.upper()
    if side not in ("BUY", "SELL"):
        raise ToolError("side must be BUY or SELL")
    if kill_switch():
        raise ToolError("kill switch is on, no proposals")
    limits = config.get("trading", {}) or {}
    if int(qty) <= 0 or int(qty) > int(limits.get("max_qty", 1)):
        raise ToolError(f"qty must be 1 to {limits.get('max_qty', 1)}")
    if len(reason.strip()) < 10:
        raise ToolError("reason must explain the trade")
    last = store.last(symbol)
    px = price or (last["ltp"] if last else None)
    mode = limits.get("mode", "paper")
    con = store.db()
    cur = con.execute("INSERT INTO proposals(ts,symbol,side,qty,price,sl,target,reason,status,mode) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (time.time(), symbol, side, int(qty), px, sl, target, reason, "pending", mode))
    pid = cur.lastrowid
    con.commit()
    resp = None
    status = "pending"
    gw = config.get("gateway_url")
    if gw:
        try:
            async with httpx.AsyncClient(timeout=10) as c:
                r = await c.post(f"{gw}/gateway/proposals", json={"id": pid, "symbol": symbol, "side": side, "qty": int(qty), "price": px, "sl": sl, "target": target, "reason": reason, "mode": mode},
                                 headers={"Authorization": f"Bearer {config.get('gateway_token', '')}"})
            resp = r.text[:500]
            status = "sent" if r.status_code < 300 else "gateway_error"
        except Exception as e:
            resp, status = str(e), "gateway_down"
    elif mode == "paper" and px:
        con.execute("INSERT INTO paper_trades(proposal_id,ts,symbol,side,qty,price) VALUES(?,?,?,?,?,?)", (pid, time.time(), symbol, side, int(qty), px))
        status = "paper_filled"
    con.execute("UPDATE proposals SET status=?, gateway_resp=? WHERE id=?", (status, resp, pid))
    con.execute("INSERT INTO journal(ts,text,ref) VALUES(?,?,?)", (time.time(), f"{side} {qty} {symbol} @ {px}: {reason}", f"proposal:{pid}"))
    con.commit()
    con.close()
    return {"proposal_id": pid, "status": status, "mode": mode, "price": px}


@tool("trade.proposals")
def proposals(status: str = "", n: int = 20):
    con = store.db()
    q = "SELECT * FROM proposals" + (" WHERE status=?" if status else "") + " ORDER BY id DESC LIMIT ?"
    rows = con.execute(q, ((status, n) if status else (n,))).fetchall()
    con.close()
    return [dict(r) for r in rows]


@tool("trade.journal_add")
def journal_add(text: str, ref: str = ""):
    con = store.db()
    con.execute("INSERT INTO journal(ts,text,ref) VALUES(?,?,?)", (time.time(), text, ref))
    con.commit()
    con.close()
    return {"ok": True}


@tool("trade.signal_log")
def signal_log(symbol: str = "", n: int = 20):
    con = store.db()
    q = "SELECT id,ts,symbol,action,confidence,reason,price FROM signals" + (" WHERE symbol=?" if symbol else "") + " ORDER BY id DESC LIMIT ?"
    rows = con.execute(q, ((symbol, n) if symbol else (n,))).fetchall()
    con.close()
    return [dict(r) for r in rows]


@tool("trade.kill_switch_status")
def ks_status():
    return {"on": kill_switch()}


@tool("trade.kill_switch_on")
def ks_on(reason: str = "manual"):
    store.flag("kill_switch", {"on": True, "reason": reason, "ts": time.time()})
    return {"on": True}


@tool("trade.paper_pnl")
def paper_pnl():
    con = store.db()
    rows = con.execute("SELECT * FROM paper_trades").fetchall()
    con.close()
    total, per = 0.0, {}
    for r in rows:
        last = store.last(r["symbol"])
        exit_px = r["exit_price"] or (last["ltp"] if last else r["price"])
        sign = 1 if r["side"] == "BUY" else -1
        pnl = (exit_px - r["price"]) * r["qty"] * sign
        total += pnl
        per[r["symbol"]] = per.get(r["symbol"], 0) + pnl
    return {"total": round(total, 2), "by_symbol": {k: round(v, 2) for k, v in per.items()}, "trades": len(rows)}
