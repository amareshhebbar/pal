# Arundhati phone node

Turns the Nothing Phone (2a) into an AI server for Arundhati and the trading AI.

## What is inside

| Part | Folder | What it does |
|---|---|---|
| Guardian | `guardian/` | Go binary. Reads battery and CPU temperature, charge and plug state. Moves between NORMAL, WARM, HOT, CRITICAL, RIDE, LOW_BATT, OVERCHARGE. Pauses and resumes services with SIGSTOP and SIGCONT. Never shuts the phone down. Sends Discord and ntfy alerts. Heartbeats out |
| Router | `pnode/router/` | One OpenAI compatible endpoint on port 8000. Priority queue (trading, chat, lf, bg) with aging. Caps tokens by heat state. Fails over phone to cloud to laptop |
| Code Mode | `pnode/codemode/` | YAML tool catalog, tool selector, stub prompts, validator, sandbox (QuickJS or Python child process), bridge with parallel `tools.all`, policy (blocked, rate limits, thermal gate, approvals), repair loop, audit log and dataset file |
| Tools | `pnode/tools/` | 71 working tools: phone, guardian, notify, memory, web, laptop, market, ta, trade, lf, meta, llm, time, math, text |
| MCP adapter | `pnode/mcp_adapter/` | Connects MCP servers from `config/mcp.yaml`, turns their tools into Code Mode tools |
| Trader | `pnode/trader/` | Kite WebSocket stream into 1 minute bars, features, `trader` model signals, paper proposals. Never places real orders |
| Laptop hands | `pnode/hands/` | Runs on the Fedora laptop. Exec with banned list and tiers, files, screenshot, mouse and keyboard, open URL |
| Services | `services/` | runit services for `termux-services` |
| Boot and widgets | `boot/`, `widget/` | Termux:Boot autostart, Termux:Widget buttons |
| Cloud | `cloud/` | Optional Oracle ARM node: `llama-server` plus router plus paper gateway |
| Tests | `tests/`, `guardian/logic_test.go`, `scripts/e2e_smoke.sh`, `evals/` | 60 Python tests, 5 Go tests, end to end smoke, 30 task model eval |

## Start here

1. `docs/IMPLEMENT.md` for the full setup, step by step, phone then laptop then cloud.
2. `docs/TESTING.md` for every test and what pass means.
3. `docs/PHONE_NODE_PLAN.md` for the plan and the reasons.

## Quick test on any Linux box (no phone, no model)

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
python -m pytest -q
(cd guardian && go test ./... && go build -o ../bin/guardian .)
./scripts/e2e_smoke.sh
```

## Not included yet

| Item | Where it goes |
|---|---|
| Live order placement | Tradewise Go risk engine on the static IP host. The gateway here only accepts paper proposals |
| layerFourth service API | `LAYERFOURTH_UPGRADE_PLAN.md` phase L2. The `lf.*` tools call it once `LF_URL` is set |
| The other catalog tools | `docs/TOOLS_CATALOG.md`. Add a function with `@tool("name")` and a YAML entry |
| Embedding based tool selection | Selector uses keyword scoring now. Fine up to a few hundred tools |
| Dynamic thread change at WARM | Guardian pauses lower services instead |
