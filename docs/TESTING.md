# Testing

## Levels

| Level | Where | Command | Needs |
|---|---|---|---|
| 1. Unit tests, Python | Laptop or phone | `python -m pytest -q` | Python deps only |
| 2. Unit tests, Go | Laptop or phone | `cd guardian && go test ./...` | Go |
| 3. Catalog check | Anywhere | `python -m pnode.cli check` | Nothing |
| 4. End to end smoke | Laptop or phone | `./scripts/e2e_smoke.sh` | Built guardian in `bin/`, no model |
| 5. Model eval | Phone with model | `python -m pnode.cli eval` | Router and model running |
| 6. Hardware tests | Phone | Section 6 below | Phone |
| 7. Soak | Phone | Section 7 below | 72 hours |

## 1. Python unit tests (60 tests)

| File | What it proves |
|---|---|
| `test_catalog.py` | Every tool has a YAML spec and an implementation. Bad YAML is rejected. Trading tools go only to the trader agent. `trade.place_order` is never offered |
| `test_validator.py` | Imports, dunder escapes, `open`, `eval`, `getattr`, async, unknown tools and blocked tools are rejected in Python and JS |
| `test_sandbox.py` | Scripts call tools through the pipe, `tools.all` runs in parallel, errors can be caught, infinite loops are killed, no builtins escape, JS works the same |
| `test_policy.py` | Blocked tools, agent filter, money needs approval, first time approval is remembered per target, rate limits, thermal gate, laptop command tiers |
| `test_engine.py` | Full Code Mode loop with a fake model: happy path, repair after validation error, repair after runtime error, give up, JS path, trader cannot place orders, eval runner |
| `test_router.py` | Local answer, failover when the phone model is down, HOT caps tokens to 256, low priority goes remote in HOT, RIDE skips the phone, priority order with aging, approvals endpoints |
| `test_trader.py` | RSI on known series, features, signal creates a paper proposal at priority 1 with the `trader` alias, low confidence and kill switch create nothing, bad model JSON becomes HOLD, CSV replay |
| `test_tools.py` | Safe maths, time parsing, position size, memory add, search, forget, vars, redaction |
| `test_mcp.py` | Starts a real MCP server over stdio, lists tools, applies exclude, calls a tool, writes the generated YAML |

Pass: `60 passed`.

## 2. Go unit tests

`guardian/logic_test.go` covers the heat ladder with hysteresis, the CRITICAL hold time, ride, low battery and plug hold, dock and forced ride, overcharge, and which services run in each state.

Pass: `ok guardian`.

## 3. Catalog check

```bash
python -m pnode.cli check
```

Pass: `spec_without_impl` and `impl_without_spec` are both empty. `sandbox_lang` shows `js` when QuickJS installed, else `python`.

## 4. End to end smoke

Starts the guardian with a fake sensor file, a fake OpenAI server, and the real router on spare ports. Then:

| Step | Pass when |
|---|---|
| Router health | `ok: true` |
| Chat through router | Fake model reply comes back |
| Code Mode time task | Sandbox runs, tool called, `ok: true` |
| Code Mode memory write | Writes to SQLite, `ok: true` |
| Fake sensor set to 47 C | Guardian goes CRITICAL within 7 seconds |
| Chat in CRITICAL | Router refuses the local model and returns an error because no remote target exists |

```bash
(cd guardian && go build -o ../bin/guardian .)
./scripts/e2e_smoke.sh
```

Pass: `passed 6 failed 0`.

## 5. Model eval

30 tasks in `evals/codemode_eval.yaml`, 19 for Arundhati and 11 for the trader. Tool results are mocked, so it is safe to run any time.

```bash
python -m pnode.cli eval
python -m pnode.cli eval --agent TR
python -m pnode.cli eval --lang python
jq '.rows[] | select(.pass == false) | {id, error, missing}' data/eval_report.json
```

| Metric | Target |
|---|---|
| `score_pct` | 70 or more for Qwen3 1.7B, 85 or more after your fine tune |
| `first_try_pct` | 55 or more |
| `avg_ms` | Under 25000 on the phone |

Run it after every model, quant, prompt or tool catalog change. Keep the reports to compare.

## 6. Hardware tests on the phone

| Test | How | Pass when |
|---|---|---|
| Sensors | `./bin/guardian -config config/guardian.json -once` | Real battery temperature and percent |
| Heat ladder | Run 10 long chats in a loop without the fan: `for i in $(seq 10); do python -m pnode.cli run "write a 300 word summary of what you can do"; done` and watch `curl -s localhost:7700/status` | WARM pauses `lf_worker` and `bg_worker`, HOT keeps trading and chat, Discord gets one message per state |
| Cooling | Same loop with the fan on | Stays NORMAL or WARM |
| Ride | Unplug | RIDE in 10 seconds, `llamaswap` paused, `kitestream` running |
| Plug back | Plug in | Back to NORMAL after 2 minutes, services resumed |
| Phantom killer | Run everything for 2 hours | No `signal 9` in logs |
| Reboot | Reboot the phone | Services up within 2 minutes |
| Overcharge | Leave plugged overnight | If charge goes past 85 percent you get one alert |
| Laptop reach | `python -m pnode.cli run "list the files in ~/projects on my laptop"` | Listing comes back |
| Approval | Ask for a tier 2 command | Discord approval request, `pnode.cli approve ID` runs it |

## 7. Soak test (72 hours)

1. Docked, fan on, all services up, trader in paper mode.
2. A cron style loop sends one Code Mode task every 5 minutes:

```bash
while true; do python -m pnode.cli run "check the phone battery and node health and log a note" >> data/soak.log 2>&1; sleep 300; done
```

3. Do one ride in the middle of the test.
4. Every 12 hours record: `free -m`, `sv status`, size of `data/`, number of state changes.

Pass when:

1. No service restart loops (`sv status` uptime grows).
2. RAM available stays within 10 percent of the first hour.
3. No state flapping (fewer than 20 state changes per day while docked).
4. `data/` grows less than 200 MB per day.
5. Every task in `soak.log` has `"ok": true` except during CRITICAL or RIDE.
