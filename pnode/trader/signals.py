import asyncio
import json
import re
import time

from .. import config, llm
from ..tools import market, ta, trade
from ..tools.timemath import is_open
from . import store

PROMPT = """You are a trading analyst. Given indicator features for {symbol} on the {tf} minute chart, decide BUY, SELL or HOLD.
Features: {features}
Rules: HOLD unless the setup is clear. Confidence is 0 to 1. Reason must cite the numbers.
Reply with JSON only: {{"action": "BUY|SELL|HOLD", "confidence": 0.0, "reason": "...", "sl": null, "target": null}}"""


def parse_signal(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {"action": "HOLD", "confidence": 0.0, "reason": "no json from model"}
    try:
        d = json.loads(m.group(0))
    except Exception:
        return {"action": "HOLD", "confidence": 0.0, "reason": "bad json from model"}
    a = str(d.get("action", "HOLD")).upper()
    d["action"] = a if a in ("BUY", "SELL", "HOLD") else "HOLD"
    try:
        d["confidence"] = max(0.0, min(1.0, float(d.get("confidence", 0))))
    except Exception:
        d["confidence"] = 0.0
    d["reason"] = str(d.get("reason", ""))[:500]
    return d


async def signal_for(symbol: str, tf: int, chat=None) -> dict:
    feats = ta.features(store.bars(symbol, tf, 120))
    chat = chat or llm.chat
    text = await chat([{"role": "user", "content": PROMPT.format(symbol=symbol, tf=tf, features=json.dumps(feats))}],
                      alias="trader", max_tokens=200, temperature=0.1, priority=1)
    sig = parse_signal(text)
    con = store.db()
    con.execute("INSERT INTO signals(ts,symbol,action,confidence,reason,price,features,source) VALUES(?,?,?,?,?,?,?,?)",
                (time.time(), symbol, sig["action"], sig["confidence"], sig["reason"], feats["close"], json.dumps(feats), "trader"))
    con.commit()
    con.close()
    sig.update(symbol=symbol, price=feats["close"])
    cfg = config.get("trading", {}) or {}
    if sig["action"] in ("BUY", "SELL") and sig["confidence"] >= float(cfg.get("min_confidence", 0.65)) and not trade.kill_switch():
        sig["proposal"] = await trade.propose_order(symbol=symbol, side=sig["action"], qty=1, reason=f"conf {sig['confidence']:.2f}: {sig['reason']}",
                                                    price=feats["close"], sl=sig.get("sl"), target=sig.get("target"))
    return sig


async def loop_forever(chat=None):
    cfg = config.get("trading", {}) or {}
    every = int(cfg.get("signal_every_s", 300))
    tf = int(cfg.get("signal_tf", 5))
    while True:
        for sym, m in market.markets().items():
            if not is_open(m.get("exchange", "NSE")):
                continue
            try:
                await signal_for(sym, tf, chat)
            except Exception as e:
                print(f"signal {sym} failed: {e}")
        await asyncio.sleep(every)
