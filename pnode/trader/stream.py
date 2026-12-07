import csv
import json
import time

from .. import config
from ..tools import market
from ..tools.timemath import is_open
from . import store


def replay_csv(path: str, symbol: str) -> int:
    n = 0
    with open(path) as f:
        for row in csv.DictReader(f):
            ts = int(float(row.get("ts") or row.get("timestamp")))
            store.add_bar(symbol, ts, float(row["open"]), float(row["high"]), float(row["low"]), float(row["close"]), float(row.get("volume") or 0))
            n += 1
    return n


def run_kite():
    from kiteconnect import KiteTicker
    tok = json.loads((config.data_dir() / "kite_token.json").read_text())
    mk = market.markets()
    by_token = {int(m["instrument_token"]): s for s, m in mk.items() if int(m.get("instrument_token") or 0)}
    if not by_token:
        raise SystemExit("set instrument_token for each market in config/markets.yaml")
    stats = {"ticks": 0, "state": "connecting", "last_ts": 0}
    kt = KiteTicker(config.get("kite_api_key"), tok["access_token"])

    def on_ticks(ws, ticks):
        for t in ticks:
            sym = by_token.get(t["instrument_token"])
            if sym:
                store.add_tick(sym, float(t["last_price"]), float(t.get("last_traded_quantity") or 0), oi=float(t.get("oi") or 0))
        stats["ticks"] += len(ticks)
        stats["last_ts"] = time.time()
        if stats["ticks"] % 200 < len(ticks):
            store.flag("stream_status", dict(stats, state="live"))

    def on_connect(ws, resp):
        ws.subscribe(list(by_token))
        ws.set_mode(ws.MODE_FULL, list(by_token))
        store.flag("stream_status", dict(stats, state="live"))

    def on_close(ws, code, reason):
        store.flag("stream_status", dict(stats, state="closed", reason=str(reason)))

    kt.on_ticks, kt.on_connect, kt.on_close = on_ticks, on_connect, on_close
    kt.connect(threaded=False)


def main():
    while True:
        exchanges = {m.get("exchange", "NSE") for m in market.markets().values()}
        if any(is_open(e) for e in exchanges):
            try:
                run_kite()
            except SystemExit:
                raise
            except Exception as e:
                store.flag("stream_status", {"state": "error", "error": str(e)[:300], "ts": time.time()})
                time.sleep(30)
        else:
            store.flag("stream_status", {"state": "market_closed", "ts": time.time()})
            time.sleep(60)
