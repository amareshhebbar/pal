from ..trader import store
from .registry import ToolError, tool


def sma(xs, n):
    return sum(xs[-n:]) / n if len(xs) >= n else None


def ema_series(xs, n):
    if len(xs) < n:
        return []
    k = 2 / (n + 1)
    e = sum(xs[:n]) / n
    out = [e]
    for x in xs[n:]:
        e = x * k + e * (1 - k)
        out.append(e)
    return out


def rsi(closes, n=14):
    if len(closes) < n + 1:
        return None
    gains, losses = 0.0, 0.0
    for i in range(1, n + 1):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0)
        losses += max(-d, 0)
    ag, al = gains / n, losses / n
    for i in range(n + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        ag = (ag * (n - 1) + max(d, 0)) / n
        al = (al * (n - 1) + max(-d, 0)) / n
    if al == 0:
        return 100.0
    return 100 - 100 / (1 + ag / al)


def atr(bars, n=14):
    if len(bars) < n + 1:
        return None
    trs = [max(b["h"] - b["l"], abs(b["h"] - p["c"]), abs(b["l"] - p["c"])) for p, b in zip(bars, bars[1:])]
    a = sum(trs[:n]) / n
    for t in trs[n:]:
        a = (a * (n - 1) + t) / n
    return a


def vwap(bars):
    pv = sum((b["h"] + b["l"] + b["c"]) / 3 * b["v"] for b in bars)
    v = sum(b["v"] for b in bars)
    return pv / v if v else None


def features(bars) -> dict:
    if len(bars) < 30:
        raise ToolError(f"need at least 30 bars, have {len(bars)}")
    c = [b["c"] for b in bars]
    e9, e21 = ema_series(c, 9), ema_series(c, 21)
    r = rsi(c)
    a = atr(bars)
    hi, lo = max(b["h"] for b in bars[-20:]), min(b["l"] for b in bars[-20:])
    return {
        "close": c[-1], "rsi14": round(r, 2) if r is not None else None, "ema9": round(e9[-1], 4), "ema21": round(e21[-1], 4),
        "ema_cross": "up" if e9[-1] > e21[-1] else "down", "atr14": round(a, 4) if a else None,
        "atr_pct": round(a / c[-1] * 100, 3) if a else None, "vwap": round(vwap(bars[-60:]) or c[-1], 4),
        "ret_5": round((c[-1] / c[-6] - 1) * 100, 3), "ret_20": round((c[-1] / c[-21] - 1) * 100, 3),
        "range_pos": round((c[-1] - lo) / (hi - lo), 3) if hi > lo else 0.5, "bars": len(bars),
    }


def _closes(symbol, tf, n):
    b = store.bars(symbol, tf, n)
    if not b:
        raise ToolError(f"no bars for {symbol}")
    return b


@tool("ta.rsi")
def t_rsi(symbol: str, period: int = 14, tf: int = 5):
    b = _closes(symbol, tf, period * 5)
    return {"symbol": symbol, "rsi": rsi([x["c"] for x in b], period)}


@tool("ta.ema")
def t_ema(symbol: str, period: int = 21, tf: int = 5):
    b = _closes(symbol, tf, period * 4)
    s = ema_series([x["c"] for x in b], period)
    return {"symbol": symbol, "ema": s[-1] if s else None}


@tool("ta.sma")
def t_sma(symbol: str, period: int = 20, tf: int = 5):
    b = _closes(symbol, tf, period)
    return {"symbol": symbol, "sma": sma([x["c"] for x in b], period)}


@tool("ta.atr")
def t_atr(symbol: str, period: int = 14, tf: int = 5):
    return {"symbol": symbol, "atr": atr(_closes(symbol, tf, period * 4), period)}


@tool("ta.vwap")
def t_vwap(symbol: str):
    return {"symbol": symbol, "vwap": vwap(_closes(symbol, 1, 375))}


@tool("ta.features")
def t_features(symbol: str, tf: int = 5):
    return {"symbol": symbol, "tf": tf, **features(_closes(symbol, tf, 120))}
