import json
import re
import time

from .. import config
from .registry import ToolError, tool

_SCHEMA = """CREATE TABLE IF NOT EXISTS facts(id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, text TEXT, source TEXT, tags TEXT);
CREATE TABLE IF NOT EXISTS vars(k TEXT PRIMARY KEY, v TEXT, ts REAL);"""
_FTS = "CREATE VIRTUAL TABLE IF NOT EXISTS facts_fts USING fts5(text, content='facts', content_rowid='id')"


def _db():
    con = config.db("memory.db")
    con.executescript(_SCHEMA)
    try:
        con.execute(_FTS)
        fts = True
    except Exception:
        fts = False
    return con, fts


@tool("memory.add")
def add(text: str, source: str = "chat", tags: list | None = None):
    con, fts = _db()
    cur = con.execute("INSERT INTO facts(ts,text,source,tags) VALUES(?,?,?,?)", (time.time(), text, source, json.dumps(tags or [])))
    if fts:
        con.execute("INSERT INTO facts_fts(rowid,text) VALUES(?,?)", (cur.lastrowid, text))
    con.commit()
    con.close()
    return {"id": cur.lastrowid}


@tool("memory.search")
def search(query: str, k: int = 5):
    con, fts = _db()
    words = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 2]
    rows = []
    if fts and words:
        q = " OR ".join(words)
        rows = con.execute("SELECT f.id,f.text,f.source,f.ts FROM facts_fts JOIN facts f ON f.id=facts_fts.rowid WHERE facts_fts MATCH ? ORDER BY rank LIMIT ?", (q, k)).fetchall()
    if not rows and words:
        like = " OR ".join("lower(text) LIKE ?" for _ in words)
        rows = con.execute(f"SELECT id,text,source,ts FROM facts WHERE {like} ORDER BY ts DESC LIMIT ?", (*[f"%{w}%" for w in words], k)).fetchall()
    con.close()
    return [dict(r) for r in rows]


@tool("memory.forget")
def forget(id: int):
    con, fts = _db()
    row = con.execute("SELECT text FROM facts WHERE id=?", (id,)).fetchone()
    if not row:
        raise ToolError(f"no fact {id}")
    if fts:
        con.execute("INSERT INTO facts_fts(facts_fts,rowid,text) VALUES('delete',?,?)", (id, row["text"]))
    con.execute("DELETE FROM facts WHERE id=?", (id,))
    con.commit()
    con.close()
    return {"ok": True}


@tool("memory.vars_get")
def vars_get(key: str):
    con, _ = _db()
    r = con.execute("SELECT v FROM vars WHERE k=?", (key,)).fetchone()
    con.close()
    return json.loads(r["v"]) if r else None


@tool("memory.vars_set")
def vars_set(key: str, value=None):
    con, _ = _db()
    con.execute("INSERT OR REPLACE INTO vars VALUES(?,?,?)", (key, json.dumps(value, default=str), time.time()))
    con.commit()
    con.close()
    return {"ok": True}
