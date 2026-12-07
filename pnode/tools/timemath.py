import ast
import operator
import re
import statistics
from datetime import datetime, timedelta, timezone

from .registry import ToolError, tool

IST = timezone(timedelta(hours=5, minutes=30))
SESSIONS = {"NSE": ("09:15", "15:30"), "NFO": ("09:15", "15:30"), "BSE": ("09:15", "15:30"), "BFO": ("09:15", "15:30"),
            "MCX": ("09:00", "23:30"), "CDS": ("09:00", "17:00"), "US": ("19:00", "01:30"), "CRYPTO": ("00:00", "23:59")}


@tool("time.now")
def now(tz: str = "IST"):
    t = datetime.now(IST if tz.upper() == "IST" else timezone.utc)
    return {"iso": t.isoformat(timespec="seconds"), "weekday": t.strftime("%A"), "epoch": int(t.timestamp())}


@tool("time.parse")
def parse(text: str):
    t = datetime.now(IST)
    m = re.match(r"in\s+(\d+)\s*(minute|min|hour|hr|day)s?", text.strip().lower())
    if m:
        n, u = int(m.group(1)), m.group(2)
        delta = timedelta(minutes=n) if u.startswith("min") else timedelta(hours=n) if u.startswith("h") else timedelta(days=n)
        return {"iso": (t + delta).isoformat(timespec="seconds")}
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d", "%H:%M", "%d %b %Y", "%d/%m/%Y"):
        try:
            d = datetime.strptime(text.strip(), fmt)
            if fmt == "%H:%M":
                d = t.replace(hour=d.hour, minute=d.minute, second=0, microsecond=0)
                if d < t:
                    d += timedelta(days=1)
            else:
                d = d.replace(tzinfo=IST)
            return {"iso": d.isoformat(timespec="seconds")}
        except ValueError:
            continue
    raise ToolError(f"cannot parse time: {text}")


def is_open(exchange: str, at: datetime | None = None) -> bool:
    at = at or datetime.now(IST)
    ex = exchange.upper()
    if ex != "CRYPTO" and at.weekday() >= 5 and ex != "US":
        return False
    start, end = SESSIONS.get(ex, SESSIONS["NSE"])
    s = at.replace(hour=int(start[:2]), minute=int(start[3:]), second=0, microsecond=0)
    e = at.replace(hour=int(end[:2]), minute=int(end[3:]), second=0, microsecond=0)
    if e <= s:
        return at >= s or at <= e
    return s <= at <= e


@tool("time.market_hours")
def market_hours(exchange: str = "MCX"):
    start, end = SESSIONS.get(exchange.upper(), SESSIONS["NSE"])
    return {"exchange": exchange.upper(), "open": is_open(exchange), "start": start, "end": end, "tz": "IST"}


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv, ast.USub: operator.neg, ast.UAdd: operator.pos}


def _ev(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
        return n.value
    if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
        if isinstance(n.op, ast.Pow) and abs(_ev(n.right)) > 100:
            raise ToolError("exponent too large")
        return _OPS[type(n.op)](_ev(n.left), _ev(n.right))
    if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
        return _OPS[type(n.op)](_ev(n.operand))
    raise ToolError("only numbers and + - * / ** % // are allowed")


@tool("math.eval")
def math_eval(expr: str):
    return {"value": _ev(ast.parse(expr, mode="eval").body)}


@tool("math.stats")
def stats(values: list):
    v = [float(x) for x in values]
    if not v:
        raise ToolError("empty list")
    return {"n": len(v), "mean": statistics.fmean(v), "std": statistics.pstdev(v), "min": min(v), "max": max(v), "median": statistics.median(v)}


@tool("math.percent_change")
def pct(old: float, new: float):
    if old == 0:
        raise ToolError("old value is zero")
    return {"pct": (new - old) / abs(old) * 100}


@tool("math.position_size")
def position_size(capital: float, risk_pct: float, entry: float, stop: float, lot_size: int = 1):
    risk = capital * risk_pct / 100
    per_unit = abs(entry - stop)
    if per_unit == 0:
        raise ToolError("entry equals stop")
    units = int(risk // (per_unit * lot_size)) * lot_size
    return {"qty": units, "lots": units // lot_size, "risk_amount": round(units * per_unit, 2)}


@tool("text.truncate_tokens")
def truncate(text: str, max_tokens: int = 500):
    limit = max_tokens * 4
    return {"text": text[:limit], "truncated": len(text) > limit}


@tool("text.regex")
def regex(pattern: str, text: str, max_matches: int = 50):
    if len(pattern) > 200:
        raise ToolError("pattern too long")
    return {"matches": re.findall(pattern, text[:200000])[:max_matches]}


@tool("text.redact")
def redact(text: str):
    t = re.sub(r"[\w.+]+@[\w]+\.[\w.]+", "[email]", text)
    t = re.sub(r"(\+91[\s]?)?[6-9]\d{9}", "[phone]", t)
    t = re.sub(r"\b\d{4}\s?\d{4}\s?\d{4}\b", "[id]", t)
    return {"text": t}
