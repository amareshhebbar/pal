import json

from .. import config
from ..trader import store
from .registry import ToolError, tool
from .timemath import is_open


def kite():
    p = config.data_dir() / "kite_token.json"
    if not p.exists():
        raise ToolError("no Kite token, run: python -m pnode.cli kite-token ACCESS_TOKEN")
    tok = json.loads(p.read_text())
    from kiteconnect import KiteConnect
    k = KiteConnect(api_key=config.get("kite_api_key"))
    k.set_access_token(tok["access_token"])
    return k


def markets() -> dict:
    return {m["symbol"]: m for m in config.load("markets.yaml").get("markets", [])}


@tool("market.quote")
def quote(symbol: str):
    m = markets().get(symbol)
    last = store.last(symbol)
    if last:
        return {"symbol": symbol, "ltp": last["ltp"], "ts": last["ts"], "source": "stream"}
    if m and m.get("kite_symbol"):
        q = kite().quote([m["kite_symbol"]])[m["kite_symbol"]]
        return {"symbol": symbol, "ltp": q["last_price"], "volume": q.get("volume"), "oi": q.get("oi"), "source": "kite"}
    raise ToolError(f"no data for {symbol}")


@tool("market.quotes")
def quotes(symbols: list):
    out = []
    for s in symbols:
        try:
            out.append(quote(s))
        except Exception as e:
            out.append({"symbol": s, "error": str(e)})
    return out


@tool("market.ohlc")
def ohlc(symbol: str, tf: int = 5, n: int = 50):
    return store.bars(symbol, tf, min(int(n), 500))


@tool("market.list")
def market_list():
    return [{"symbol": k, "exchange": v.get("exchange"), "open": is_open(v.get("exchange", "NSE"))} for k, v in markets().items()]


@tool("market.token_status")
def token_status():
    p = config.data_dir() / "kite_token.json"
    if not p.exists():
        return {"valid": False, "reason": "missing"}
    try:
        kite().profile()
        return {"valid": True}
    except Exception as e:
        return {"valid": False, "reason": str(e)[:200]}


@tool("market.stream_status")
def stream_status():
    return store.flag("stream_status") or {"state": "unknown"}
