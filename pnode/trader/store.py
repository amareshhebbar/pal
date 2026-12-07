import json
import time

from .. import config

_SCHEMA = """
CREATE TABLE IF NOT EXISTS bars(symbol TEXT, ts INTEGER, o REAL, h REAL, l REAL, c REAL, v REAL, PRIMARY KEY(symbol, ts));
CREATE TABLE IF NOT EXISTS last(symbol TEXT PRIMARY KEY, ltp REAL, ts REAL, vol REAL, oi REAL);
CREATE TABLE IF NOT EXISTS signals(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, symbol TEXT, action TEXT, confidence REAL, reason TEXT, price REAL, features TEXT, source TEXT);
CREATE TABLE IF NOT EXISTS proposals(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, symbol TEXT, side TEXT, qty INTEGER, price REAL, sl REAL, target REAL, reason TEXT, status TEXT, mode TEXT, gateway_resp TEXT);
CREATE TABLE IF NOT EXISTS paper_trades(id INTEGER PRIMARY KEY AUTOINCREMENT, proposal_id INTEGER, ts REAL, symbol TEXT, side TEXT, qty INTEGER, price REAL, closed_ts REAL, exit_price REAL);
CREATE TABLE IF NOT EXISTS journal(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, text TEXT, ref TEXT);
CREATE TABLE IF NOT EXISTS flags(k TEXT PRIMARY KEY, v TEXT);
"""


def db():
    con = config.db("trading.db")
    con.executescript(_SCHEMA)
    return con


def add_tick(symbol: str, price: float, volume: float = 0.0, ts: float | None = None, oi: float = 0.0):
    ts = ts or time.time()
    minute = int(ts // 60 * 60)
    con = db()
    r = con.execute("SELECT o,h,l,c,v FROM bars WHERE symbol=? AND ts=?", (symbol, minute)).fetchone()
    if r:
        con.execute("UPDATE bars SET h=?, l=?, c=?, v=? WHERE symbol=? AND ts=?", (max(r["h"], price), min(r["l"], price), price, r["v"] + volume, symbol, minute))
    else:
        con.execute("INSERT INTO bars VALUES(?,?,?,?,?,?,?)", (symbol, minute, price, price, price, price, volume))
    con.execute("INSERT OR REPLACE INTO last VALUES(?,?,?,?,?)", (symbol, price, ts, volume, oi))
    con.commit()
    con.close()


def add_bar(symbol: str, ts: int, o: float, h: float, l: float, c: float, v: float = 0.0):
    con = db()
    con.execute("INSERT OR REPLACE INTO bars VALUES(?,?,?,?,?,?,?)", (symbol, int(ts), o, h, l, c, v))
    con.execute("INSERT OR REPLACE INTO last VALUES(?,?,?,?,?)", (symbol, c, float(ts), v, 0))
    con.commit()
    con.close()


def bars(symbol: str, minutes: int = 1, n: int = 200) -> list:
    con = db()
    rows = con.execute("SELECT ts,o,h,l,c,v FROM bars WHERE symbol=? ORDER BY ts DESC LIMIT ?", (symbol, n * minutes)).fetchall()
    con.close()
    rows = [dict(r) for r in reversed(rows)]
    if minutes <= 1:
        return rows
    out = {}
    for r in rows:
        k = r["ts"] // (60 * minutes)
        b = out.get(k)
        if not b:
            out[k] = dict(r, ts=k * 60 * minutes)
        else:
            b.update(h=max(b["h"], r["h"]), l=min(b["l"], r["l"]), c=r["c"], v=b["v"] + r["v"])
    return list(out.values())[-n:]


def last(symbol: str):
    con = db()
    r = con.execute("SELECT * FROM last WHERE symbol=?", (symbol,)).fetchone()
    con.close()
    return dict(r) if r else None


def flag(k: str, v=None):
    con = db()
    if v is None:
        r = con.execute("SELECT v FROM flags WHERE k=?", (k,)).fetchone()
        con.close()
        return json.loads(r["v"]) if r else None
    con.execute("INSERT OR REPLACE INTO flags VALUES(?,?)", (k, json.dumps(v)))
    con.commit()
    con.close()
    return v
