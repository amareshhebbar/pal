import json
import time

from .. import config

_SCHEMA = """CREATE TABLE IF NOT EXISTS runs(
 id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, agent TEXT, task TEXT, lang TEXT, code TEXT,
 ok INTEGER, result TEXT, error TEXT, calls TEXT, attempts INTEGER, ms INTEGER, model TEXT)"""


def record(run: dict):
    con = config.db()
    con.execute(_SCHEMA)
    con.execute(
        "INSERT INTO runs(ts,agent,task,lang,code,ok,result,error,calls,attempts,ms,model) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (time.time(), run.get("agent"), run.get("task"), run.get("lang"), run.get("code"), int(bool(run.get("ok"))),
         json.dumps(run.get("result"), default=str)[:20000], run.get("error"), json.dumps(run.get("calls"), default=str),
         run.get("attempts"), run.get("ms"), run.get("model")),
    )
    con.commit()
    con.close()
    with open(config.data_dir() / "codemode_dataset.jsonl", "a") as f:
        f.write(json.dumps({"task": run.get("task"), "agent": run.get("agent"), "lang": run.get("lang"),
                            "code": run.get("code"), "ok": run.get("ok"), "tools": [c["name"] for c in run.get("calls") or []]}) + "\n")


def recent(n: int = 20) -> list:
    con = config.db()
    con.execute(_SCHEMA)
    rows = [dict(r) for r in con.execute("SELECT id,ts,agent,task,lang,ok,error,ms FROM runs ORDER BY id DESC LIMIT ?", (n,))]
    con.close()
    return rows
