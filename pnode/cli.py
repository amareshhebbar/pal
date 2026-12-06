import argparse
import asyncio
import json
import sys
import time

from . import config


def cmd_router(a):
    from .router.app import main
    main()


def cmd_hands(a):
    from .hands.agent import main
    main()


def cmd_trader(a):
    from .trader.signals import loop_forever
    asyncio.run(loop_forever())


def cmd_stream(a):
    from .trader.stream import main
    main()


def cmd_replay(a):
    from .trader.stream import replay_csv
    print(json.dumps({"bars": replay_csv(a.csv, a.symbol)}))


def cmd_signal(a):
    from .trader.signals import signal_for
    print(json.dumps(asyncio.run(signal_for(a.symbol, a.tf)), indent=2, default=str))


def cmd_run(a):
    import httpx
    r = httpx.post(f"{config.get('router_url')}/codemode/run", json={"task": a.task, "agent": a.agent, "priority": a.priority}, timeout=300)
    print(json.dumps(r.json(), indent=2, default=str))


def cmd_mcp_sync(a):
    from .mcp_adapter.adapter import sync
    print(json.dumps(asyncio.run(sync()), indent=2))


def cmd_kite_token(a):
    p = config.data_dir() / "kite_token.json"
    p.write_text(json.dumps({"access_token": a.token, "ts": time.time()}))
    print(f"saved {p}")


def cmd_kite_login(a):
    import os
    from kiteconnect import KiteConnect
    k = KiteConnect(api_key=config.get("kite_api_key"))
    if not a.request_token:
        print(k.login_url())
        return
    s = k.generate_session(a.request_token, api_secret=os.environ["KITE_API_SECRET"])
    (config.data_dir() / "kite_token.json").write_text(json.dumps({"access_token": s["access_token"], "ts": time.time()}))
    print("token saved")


def cmd_approve(a):
    from .codemode import approvals
    if not a.id:
        print(json.dumps(approvals.pending(), indent=2, default=str))
        return
    print(approvals.decide(a.id, not a.reject))


def cmd_check(a):
    from .codemode import catalog, runtime
    from .tools import registry
    specs = catalog.load()
    reg = registry.load_all()
    missing_impl = sorted(n for n, s in specs.items() if n not in reg and s.approval != "blocked")
    missing_spec = sorted(n for n in reg if n not in specs)
    print(json.dumps({"specs": len(specs), "implemented": len(reg), "spec_without_impl": missing_impl, "impl_without_spec": missing_spec,
                      "sandbox_lang": runtime.pick_lang(config.get("codemode.runtime", "auto")), "quickjs": runtime.quickjs_available(),
                      "data_dir": str(config.data_dir())}, indent=2))
    sys.exit(1 if missing_spec else 0)


def cmd_eval(a):
    from .evalrun import run_eval
    rep = asyncio.run(run_eval(a.file, a.agent, a.limit, a.lang))
    print(json.dumps(rep["summary"], indent=2))
    (config.data_dir() / "eval_report.json").write_text(json.dumps(rep, indent=2, default=str))


def main():
    p = argparse.ArgumentParser(prog="pnode")
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("router").set_defaults(fn=cmd_router)
    sp.add_parser("hands").set_defaults(fn=cmd_hands)
    sp.add_parser("trader").set_defaults(fn=cmd_trader)
    sp.add_parser("stream").set_defaults(fn=cmd_stream)
    sp.add_parser("check").set_defaults(fn=cmd_check)
    sp.add_parser("mcp-sync").set_defaults(fn=cmd_mcp_sync)
    x = sp.add_parser("replay"); x.add_argument("csv"); x.add_argument("symbol"); x.set_defaults(fn=cmd_replay)
    x = sp.add_parser("signal"); x.add_argument("symbol"); x.add_argument("--tf", type=int, default=5); x.set_defaults(fn=cmd_signal)
    x = sp.add_parser("run"); x.add_argument("task"); x.add_argument("--agent", default="AR"); x.add_argument("--priority", default="chat"); x.set_defaults(fn=cmd_run)
    x = sp.add_parser("kite-token"); x.add_argument("token"); x.set_defaults(fn=cmd_kite_token)
    x = sp.add_parser("kite-login"); x.add_argument("request_token", nargs="?"); x.set_defaults(fn=cmd_kite_login)
    x = sp.add_parser("approve"); x.add_argument("id", nargs="?"); x.add_argument("--reject", action="store_true"); x.set_defaults(fn=cmd_approve)
    x = sp.add_parser("eval"); x.add_argument("--file", default=str(config.ROOT / "evals" / "codemode_eval.yaml")); x.add_argument("--agent", default=""); x.add_argument("--limit", type=int, default=0); x.add_argument("--lang", default=None); x.set_defaults(fn=cmd_eval)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
