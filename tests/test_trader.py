import math

from conftest import fake_chat
from pnode.tools import ta, trade
from pnode.trader import signals, store


def seed(symbol="CRUDEOIL", n=200, start=5400.0):
    t0 = 1_800_000_000 // 60 * 60
    for i in range(n):
        c = start + 30 * math.sin(i / 9) + i * 0.2
        store.add_bar(symbol, t0 + 60 * i, c - 1, c + 3, c - 3, c, 100 + i)


def test_rsi_known():
    up = [float(i) for i in range(1, 40)]
    assert ta.rsi(up) == 100.0
    down = [float(40 - i) for i in range(40)]
    assert ta.rsi(down) < 1


def test_features():
    seed()
    f = ta.t_features("CRUDEOIL", 5)
    for k in ("rsi14", "ema9", "ema21", "atr14", "vwap", "range_pos"):
        assert f[k] is not None


async def test_signal_creates_paper_proposal():
    seed()
    chat = fake_chat(['{"action": "BUY", "confidence": 0.8, "reason": "rsi 28 and ema cross up", "sl": 5350, "target": 5480}'])
    sig = await signals.signal_for("CRUDEOIL", 5, chat)
    assert sig["action"] == "BUY"
    assert sig["proposal"]["status"] == "paper_filled"
    assert trade.paper_pnl()["trades"] == 1
    assert chat.calls[0]["priority"] == 1 and chat.calls[0]["alias"] == "trader"


async def test_low_confidence_and_kill_switch():
    seed()
    s1 = await signals.signal_for("CRUDEOIL", 5, fake_chat(['{"action": "SELL", "confidence": 0.3, "reason": "weak"}']))
    assert "proposal" not in s1
    trade.ks_on("test")
    s2 = await signals.signal_for("CRUDEOIL", 5, fake_chat(['{"action": "BUY", "confidence": 0.9, "reason": "strong setup here"}']))
    assert "proposal" not in s2


def test_parse_signal_garbage():
    assert signals.parse_signal("no json")["action"] == "HOLD"
    assert signals.parse_signal('{"action": "YOLO", "confidence": 5}') == {"action": "HOLD", "confidence": 1.0, "reason": ""}


def test_replay_csv(tmp_path):
    from pnode.trader.stream import replay_csv
    p = tmp_path / "b.csv"
    p.write_text("ts,open,high,low,close,volume\n1800000000,1,2,0.5,1.5,10\n1800000060,1.5,2.5,1,2,12\n")
    assert replay_csv(str(p), "TEST") == 2
    assert store.last("TEST")["ltp"] == 2.0
