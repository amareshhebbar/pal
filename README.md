<div align="center">

<pre>
   
 ╷ ╷ ╷ ╷ ╷
 ┌─┴─┴─┴─┴─┴─┐
 ─┤           ├─
 ─┤    pal    ├─
 ─┤           ├─
 └─┬─┬─┬─┬─┬─┘
 ╵ ╵ ╵ ╵ ╵

   
</pre>

</div>

## pal

AI that runs inside your phone. The model lives on your phone, thinks on your phone's own chip, and your chats never leave your device. No cloud, no account, no fees.

Works offline. Your laptop can also use the phone's AI over Wi-Fi.

## How it works

Normal AI apps send your message to a company's server. pal doesn't. The model is downloaded to your phone and runs on the phone itself.

## What it does

- Chat with AI, fully on the phone
- Run small jobs: the AI writes code, runs it in a locked sandbox (check battery, send alerts, do maths)
- Send alerts to Discord or ntfy
- Watch phone heat and battery, pause work if too hot
- Optional market signals and paper trades (fake money only)
- Serve your laptop over Wi-Fi

## Parts

- **llama.cpp** — runs the model on the phone
- **llama-swap** — swaps models to save memory
- **router** — front door, takes requests and queues them
- **guardian** — watches heat, battery, health
- **codemode** — AI writes code, runs it in a sandbox
- **widgets** — home screen buttons to start/stop/check

## Requirements

- Android phone, 6 GB RAM minimum, 8 GB better
- 3–5 GB free space
- Termux from F-Droid (not Play Store)

Small models (1B–3B) run fine on most phones.

## Setup

```bash
pkg update -y
pkg install -y git
git clone https://github.com/amareshhebbar/pal.git ~/pal
cd ~/pal
bash scripts/install_termux.sh
```

Then:

```bash
nano config/secrets.env        # add tokens, most can stay empty
bash scripts/fetch_models.sh   # download a model
```

Close Termux fully, open again, then:

```bash
sv up guardian
sv up llamaswap
sv up router
curl http://127.0.0.1:8000/health
```

`"ok": true` means it's running.

## Usage

Chat:

```bash
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "arundhati", "messages": [{"role": "user", "content": "hello"}]}'
```

Run a job:

```bash
curl http://127.0.0.1:8000/codemode/run \
  -H "Content-Type: application/json" \
  -d '{"task": "check battery temperature and tell me if it is hot"}'
```

From a laptop on the same Wi-Fi: use the phone's IP and send `ROUTER_TOKEN` as a Bearer token.

## Safety

- AI code runs in a sandbox: no files, no internet, time and memory limits
- Risky actions ask for approval first
- Real stock orders are not wired, paper trades only
- Kill switch stops everything
- Guardian pauses work when the phone gets hot

## Notes

- Small models are slower than cloud AI. That's the trade for privacy.
- Heavy use drains battery and warms the phone. Keep it plugged in.
- First install compiles on the phone and takes time.

## Tests

```bash
source .venv/bin/activate
pip install pytest pytest-asyncio
pytest
```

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
