# Arundhati Phone Node: Planning Sheet

Folder: `Arundhati/phone_node/`
Device: Nothing Phone (2a), 8 GB RAM (plus 2 GB virtual RAM), Dimensity 7200 Pro
Date: 6 Dec 2026

## Decisions taken from your answers

| Topic | Decision |
|---|---|
| Base model | Qwen3 1.7B GGUF. Default quant Q5_K_M. Q4_0 and Q8_0 get benchmarked in Phase 1 |
| Phone role | Primary AI brain when docked. Navigation phone when riding |
| Laptop role | Hands only. Arundhati reaches it over Tailscale to run commands, screen, files |
| Trading | Brain runs on phone. Order placement goes only through a static IP host |
| Remote access | Tailscale |
| Alerts | Discord through Arundhati, plus ntfy as a backup channel |
| Heat | Never shut the phone. Pause processes and let it cool |
| Priority | 1 trading, 2 Arundhati chat, 3 layerFourth, 4 background |
| layerFourth browser | Both: proot Chromium and phone Chrome over CDP |
| Code Mode runtime | QuickJS sandbox first, Python subprocess sandbox as fallback (see Section 6) |
| Language | Go for the guardian. Python for everything else |
| Models | Config driven. Any GGUF works. Custom Arundhati and trading models swap in later |

## Two hard facts that shape this plan

1. **Static IP for orders.** Since 1 April 2026, Zerodha needs a static IP for every API order. The WebSocket market data stream, orderbook and positions APIs still work from any IP (source: support.zerodha.com static IP article). A phone on WiFi or mobile data has no static IP. So the phone can read market data and produce signals, but orders must leave from a static IP host.
2. **Riding conflicts with serving.** On the bike the phone is unplugged, in the sun, running GPS, Maps and mobile data. Running the model at the same time will overheat it and drain the battery. So the brain must fail over to another node while you ride.

## The fix: three nodes on one tailnet

| Node | Hardware | Role | Always on |
|---|---|---|---|
| `phone` | Nothing Phone (2a) | Main brain when docked: `llama-server`, Code Mode, guardian, layerFourth light jobs | When docked |
| `cloud` | Oracle Cloud Always Free ARM VM (optional but strongly advised) | Fallback brain, order gateway with static IP, Opus judge through the Claude CLI, heartbeat watcher | Yes |
| `fedora` | Your laptop | Hands: terminal, screen, files, heavy jobs, Tradewise UI | When you turn it on |

About the cloud node: Oracle's free ARM tier is no longer 4 cores and 24 GB. Since 15 June 2026 the Always Free A1 allowance is 2 OCPUs and 12 GB of RAM for free tier accounts (source: InfoQ, July 2026). That is still enough to run Qwen3 1.7B all day on CPU, and it gives you a fixed public IP for Kite orders. Signup needs a card for verification, and ARM capacity in Mumbai is often full, so we retry with a script. If you skip it, the laptop becomes the fallback brain and the order gateway (you need a static IP there for orders anyway).

Without a cloud node, a ride means no brain until you dock again or the laptop is on. Trading signals stop during that time.

```
                 Tailscale tailnet (amareshhebbar@github)
   +-----------------+      +-----------------+      +-----------------+
   |  phone          |      |  cloud (opt)    |      |  fedora laptop  |
   |  guardian (Go)  |<---->|  llama-server   |<---->|  hands agent    |
   |  llama-swap     |      |  order gateway  |      |  Tradewise UI   |
   |  llama-server   |      |  heartbeat      |      |  heavy jobs     |
   |  router         |      |  Opus judge     |      |  layerFourth    |
   |  codemode       |      +-----------------+      |  full mode      |
   |  layerFourth lite                                +-----------------+
   +-----------------+
           |  Discord bot, ntfy, Kite WebSocket (data only)
```

## 1. Project Definition

### What we build

A folder `Arundhati/phone_node/` that turns the phone into a self managed AI server:

1. **Guardian (Go binary).** Reads battery temperature, CPU thermal zones, charge level, plug state, RAM and process list every 5 seconds. Applies the thermal policy. Pauses and resumes processes with SIGSTOP and SIGCONT. Never shuts the phone down. Sends alerts.
2. **Inference layer.** `llama-server` behind `llama-swap`. Model aliases `arundhati`, `trader`, `coder`, `embed`. Only one chat model in RAM at a time on 8 GB.
3. **Router (Python, FastAPI).** One OpenAI compatible endpoint on port 8000. Priority queue with 4 levels. Reads the guardian state. Fails over to `cloud` or `fedora` when the phone is hot, riding or down.
4. **Code Mode engine.** `tools.yaml` catalog, stub generator, sandbox runner, tool bridge, policy engine, audit log, repair loop.
5. **MCP adapter.** Connects MCP servers through the Python MCP SDK and turns their tools into `tools.yaml` entries automatically.
6. **Laptop hands agent.** A small authenticated service on the laptop. Arundhati on the phone calls it over Tailscale to run commands, read files, take screenshots and control mouse and keyboard. Uses Arundhati's existing YAML terminal tiers and banned command list.
7. **Trading brain.** Market data stream from Kite (any IP), feature pipeline, signal model call, signal log. Orders are only proposals sent to the order gateway on the static IP host.
8. **layerFourth lite.** layerFourth jobs from the queue, using the phone LLM through the router, browser through proot Chromium or phone Chrome CDP. Full plan in `LAYERFOURTH_UPGRADE_PLAN.md`.
9. **Ops.** `termux-services` for every process, Termux:Boot autostart, Termux:Widget buttons, sshd, logs with rotation, heartbeat to the cloud node and healthchecks.io.

### Out of scope for this build

1. Fine tuning the custom Arundhati and trading models. Only the swap slot is built now.
2. Root access. Everything works without root.
3. GPU or NPU inference. CPU only.
4. layerFourth Phase 14 Chromium fork.
5. Voice calls on the phone. Calls stay on the laptop Asterisk setup.

## 2. Hardware budget

### RAM on an 8 GB phone

| Item | Approx RAM |
|---|---|
| Android, Nothing launcher, system services | 2.5 to 3 GB |
| Google Maps during a ride | 0.4 to 0.6 GB |
| Termux base, Python router, guardian | 0.2 GB |
| Qwen3 1.7B Q5_K_M weights | 1.3 GB |
| KV cache, 8192 tokens, q8_0 | 0.5 GB |
| Embedding model (Qwen3 Embedding 0.6B Q4 or bge small) | 0.1 to 0.4 GB |
| layerFourth with proot Chromium | 0.8 to 1 GB |
| layerFourth with phone Chrome over CDP | 0.3 to 0.5 GB (Chrome is outside Termux) |
| moondream vision fallback | 1.7 GB, so only when the chat model is unloaded |

Result: model plus router plus layerFourth on phone Chrome fits. proot Chromium plus model fits only with nothing else running. Vision fallback runs only through `llama-swap` swapping the chat model out.

The 2 GB virtual RAM is storage used as swap. It can stall inference when model pages get pushed to storage. We test with it on and off in Phase 1 and keep the faster setting.

### Quant choice for Qwen3 1.7B

| Quant | Size | Why |
|---|---|---|
| Q5_K_M (default) | about 1.26 GB | Small models lose more accuracy at 4 bit. Tool code from a 1.7B model needs every bit of accuracy |
| Q4_0 (speed test) | about 1.05 GB | If the CPU reports `i8mm`, llama.cpp repacks Q4_0 into a faster layout. This can make prompt reading much faster |
| Q8_0 (quality test) | about 1.83 GB | Best quality. Probably too slow and too big next to Maps |

Phase 1 picks the winner with `llama-bench` and a 30 question Code Mode eval.

### Cores

2 fast A715 cores and 6 slow A510 cores. Expect `-t 2` or `-t 3` to win. Running both slots shares the same fast cores, so total speed stays the same and only waiting time improves.

## 3. Thermal policy and cooling

### Guardian states

Battery temperature comes from `termux-battery-status`. CPU temperature comes from `/sys/class/thermal/thermal_zone*/temp` if Android lets Termux read it. Phase 0 checks which zones are readable.

| State | Enter at (battery) | Leave at | Actions |
|---|---|---|---|
| NORMAL | below 39 C | | Everything runs. Threads as benchmarked |
| WARM | 39 C | 37 C | Threads down to 2. layerFourth and background jobs paused (SIGSTOP). New jobs queue |
| HOT | 42 C | 39 C | Only trading signals and short Arundhati replies (max 256 tokens). Long requests fail over to cloud or laptop |
| CRITICAL | 46 C | 40 C held for 3 minutes | SIGSTOP on every AI process, `llama-server` included. Router sends all traffic to failover. Discord and ntfy alert. Phone stays on |
| RIDE | Unplugged, or Maps trigger from MacroDroid | Plugged in for 2 minutes and below 39 C | Model unloaded. Only guardian, router (as relay) and Kite data stream stay alive. All AI work goes to failover |
| LOW_BATT | below 35 percent while unplugged | Plugged in | Same as RIDE plus Kite stream stopped |
| OVERCHARGE | above 85 percent while plugged | below 80 percent | Alert only. It means the Nothing OS charge cap is not working |

Each state change is written to a log and sent as one Discord message, with a 10 minute cooldown per state so it does not spam.

### Keeping it cool in server mode

1. Take the phone out of its case. Cases trap heat.
2. Stand it upright on an aluminium stand or lay it on an aluminium laptop cooler plate. Metal pulls heat out of the back glass.
3. Point a small USB desk fan at the back of the phone. This is the biggest single gain and costs about 300 to 500 rupees.
4. Avoid Peltier clip coolers left on all day. They can cause condensation inside the phone, and the back gets wet.
5. Charge with a slow 10 to 18 W charger in server mode, not the 45 W fast charger. Fast charging is a big heat source.
6. Turn on Nothing OS Custom Charging Mode at 80 percent (Settings, Battery, Battery health). Some users report it charging past the cap after OS updates, so the guardian also watches for this.
7. Keep the screen off. Set the lowest brightness, 60 Hz refresh, and dark mode.
8. Use WiFi and turn off 5G when docked. The 5G modem heats the phone.
9. Keep it away from windows and direct sun. Room air matters more than anything in Bengaluru summers.
10. Reduce threads before the heat comes. The guardian drops threads early at WARM so it rarely reaches HOT.

### Keeping it safe on rides

1. RIDE mode unloads the model. Maps and GPS alone already heat the phone in a bike mount.
2. A mount with an open back is better than a closed case mount.
3. If the phone goes above 44 C on a ride, the guardian kills the Kite stream too and sends one alert.

## 4. Remote access with Tailscale

Your tailnet has only `fedora` right now. Steps to add the phone:

1. Install Tailscale from the Play Store on the Nothing phone.
2. Sign in with the same GitHub account (`amareshhebbar@github`).
3. In the admin console, rename the machine to `phone`.
4. Turn on MagicDNS in the DNS tab so you can use `phone` and `fedora` instead of IPs.
5. In Access controls, allow `phone` to reach `fedora` port 7800 (hands agent) and `fedora` to reach `phone` ports 8022 (ssh) and 8000 (router).
6. Disable key expiry for `phone`, `fedora` and `cloud` so they never drop off after 180 days.

Tailscale on Android takes the VPN slot. Termux traffic goes through it automatically.

## 5. Process and service layout on the phone

| Service (`termux-services` name) | Port | Starts at boot | Priority |
|---|---|---|---|
| `guardian` | 7700 (local status API) | Yes | Highest, never paused |
| `llamaswap` | 8080 | Yes | Paused only at CRITICAL |
| `router` | 8000 | Yes | Never paused |
| `codemode` | inside router | Yes | Paused at CRITICAL |
| `kitestream` | none | Yes in market hours | Paused only at LOW_BATT and CRITICAL |
| `trader` | none | Yes in market hours | Priority 1 |
| `arundhati` | none | Yes | Priority 2 |
| `lf_worker` | none | Yes | Priority 3, paused at WARM |
| `bg_worker` | none | Yes | Priority 4, paused at WARM |
| `sshd` | 8022 | Yes | Never paused |

Termux:Boot runs `termux-wake-lock` and then `sv-enable` for each service. Termux:Widget gets four buttons: `status`, `ride`, `dock`, `restart_all`.

## 6. Code Mode design

### Why not plain tool calling

A 1.7B model gets confused by long JSON schema lists and every tool call costs a full model round trip. In Code Mode the model sees short typed stubs and writes one script that calls many tools, loops and filters. The host runs the script and returns only the final result.

### Sandbox choice

| Option | Start time | RAM per run | Isolation | Works in native Termux |
|---|---|---|---|---|
| QuickJS (JS) | about 1 ms | about 1 to 3 MB | Strong: no fs, no network, memory and time limits | Needs a test build in Phase 3 |
| Full WASM (wasmtime + python.wasm) | 200 to 500 ms | 30 MB or more | Strongest | No official Android wheel. Only inside proot |
| Python subprocess + rlimits + pipe bridge | 30 to 60 ms (with a warm pool: about 2 ms) | 15 MB | Medium: process limits, no network by policy, tools only over a pipe | Yes |
| `exec` with fewer builtins | 0 ms | 0 | None. Easy to escape | Do not use |

Recommendation: **QuickJS as the default runtime.** It gives you WASM level isolation at the lowest latency, and it can run several scripts at once with almost no RAM cost. The **Python subprocess pool** is the fallback for scripts that need numpy or pandas maths (trading features). Both runtimes share the same YAML catalog, the same stub generator and the same bridge, so the runtime is one config value per tool group.

Phase 3 starts with a 1 day spike: build the `quickjs` Python binding in Termux. If it fails, build QuickJS from source with clang and talk to it over stdin and stdout. If both fail, the Python pool becomes the default and QuickJS moves to the cloud node.

### Parallel tool calls

QuickJS calls are synchronous inside the sandbox. To get real parallel work, the sandbox exposes `tools.all([...])`. The host runs those calls with `asyncio.gather` and returns all results together. Example the model would write:

```js
const syms = ["CRUDEOIL", "GOLD", "SILVER"];
const quotes = tools.all(syms.map(s => ["market.quote", {symbol: s}]));
const weak = quotes.filter(q => q.rsi < 30).map(q => q.symbol);
if (weak.length) tools.notify.discord({text: "RSI under 30: " + weak.join(", ")});
return {weak};
```

### tools.yaml entry format

```yaml
market.quote:
  desc: Live quote with RSI and VWAP for one instrument
  args: {symbol: str, exchange: "MCX|NSE|NFO|BFO"}
  returns: "{symbol: str, ltp: float, rsi: float, vwap: float, ts: str}"
  side_effect: none
  approval: never
  host: phone
  runtime: any
  timeout_ms: 3000
  rate_limit: 10/s
  cache_ttl_s: 1
  tags: [trading, read]
```

Side effect classes: `none`, `write_local`, `write_remote`, `comm` (sends a message to a person), `money`, `system` (laptop commands). Approval values: `never`, `first_time`, `always`, `blocked`.

### Request flow

1. The router gets a request with a priority header and a model alias.
2. A tool selector (keyword match plus embeddings) picks the 10 to 25 most relevant tools from the full catalog.
3. The stub generator writes compact typed stubs for only those tools. Target: under 600 tokens.
4. The model writes one script with `/no_think`.
5. The validator checks syntax and blocks calls to tools that were not offered.
6. The policy engine checks every tool call at runtime: side effect class, approval, rate limits, thermal state.
7. The script runs with limits: 64 MB memory, 20 second wall time, 50 tool calls max.
8. On an error, the error and the script go back to the model once (repair loop).
9. The result, script, tool calls and timings go to the audit log in SQLite and to the Hugging Face dataset sync used for your later fine tune.

### Money tools

`money` class tools never run inside a script. A call to `trade.propose_order` only writes a pending order. The order gateway on the static IP host checks the risk rules from your Go risk engine, then asks you on Discord with Approve and Reject buttons, then places it. Arundhati has no access to any `trade.*` write tool at all.

## 7. MCP integration

1. `mcp.yaml` lists the MCP servers (command or URL, env, which tools to keep).
2. On startup, the adapter connects each server with the Python MCP SDK, reads its tool list and writes generated entries into `tools.generated.yaml` with side effect `write_remote` by default until you mark them.
3. Calls from the sandbox to MCP tools go through the same bridge and policy engine.
4. Heavy MCP servers (Node based ones) run on the laptop or cloud node and are reached over Tailscale with the streamable HTTP transport, so the phone stays light.

The full list of candidate servers is in `MCP_CATALOG.md`. The full list of tools is in `TOOLS_CATALOG.md`.

## 8. Laptop hands agent

1. Runs on `fedora` as a user systemd service, listening only on the Tailscale IP, port 7800.
2. Auth: a shared secret plus a check that the caller is the `phone` or `cloud` Tailscale IP.
3. Endpoints: `exec`, `read_file`, `write_file`, `list_dir`, `screenshot`, `mouse`, `keyboard`, `open_app`, `status`, `shutdown_request`.
4. Reuses Arundhati's YAML terminal tiers and banned command list. Tier 3 commands need your go on Discord.
5. Wake on LAN: if the laptop is asleep and the phone is on the same home WiFi, the phone sends a magic packet first. This needs Wake on LAN turned on in BIOS and on the NIC. It does not work from outside home unless a node on the home network sends it.

## 9. Folder tree

```
Arundhati/
  phone_node/
    guardian/
      main.go
      sensors.go
      policy.go
      procs.go
      alerts.go
      go.mod
    router/
      app.py
      queue.py
      failover.py
      health_client.py
    codemode/
      catalog.py
      selector.py
      stubs.py
      validator.py
      policy.py
      bridge.py
      runtime_quickjs.py
      runtime_pyproc.py
      sandbox_child.py
      repair.py
      audit.py
    mcp_adapter/
      adapter.py
      generate.py
    tools/
      phone.py
      market.py
      trade.py
      notify.py
      memory.py
      laptop.py
      web.py
      layerfourth.py
    trader/
      stream.py
      features.py
      signals.py
      propose.py
    hands/
      agent.py
      tiers.py
      fedora_service.service
    config/
      node.yaml
      models.yaml
      llama-swap.yaml
      thermal.yaml
      tools.yaml
      mcp.yaml
      failover.yaml
    services/
      guardian/run
      llamaswap/run
      router/run
      kitestream/run
      trader/run
      lf_worker/run
      bg_worker/run
    boot/
      start.sh
    widget/
      status.sh
      ride.sh
      dock.sh
      restart_all.sh
    scripts/
      install_termux.sh
      bench.sh
      fetch_models.sh
      eval_codemode.py
    tests/
    README.md
```

## 10. Phased Architecture

| Phase | Name | Output |
|---|---|---|
| P0 | Phone base setup | Termux stack installed, phantom killer off, Tailscale and ssh working, sensors probed |
| P1 | Inference and benchmark | llama.cpp built, quant and thread count chosen, `llama-swap` running with aliases |
| P2 | Guardian | Go binary with thermal states, ride mode, alerts, process pause and resume |
| P3 | Router and queue | Priority queue, guardian aware admission, failover to cloud and laptop |
| P4 | Code Mode core | YAML catalog, selector, stubs, sandbox runtimes, bridge, policy, audit, repair loop |
| P5 | Tools wave 1 | phone, notify, memory, time, math, web fetch, laptop hands |
| P6 | Trading brain | Kite stream, features, signal model, proposal flow to order gateway |
| P7 | MCP adapter | MCP servers turned into tools, remote MCP over Tailscale |
| P8 | layerFourth on phone | Job worker, both browser modes, uses router (detail in its own plan) |
| P9 | Cloud node (optional) | Oracle ARM VM with `llama-server`, order gateway, heartbeat watcher, Opus judge |
| P10 | Ops and soak | Boot autostart, widgets, log rotation, 72 hour soak test, model swap drill |

## 11. Task Execution Matrix

### P0 Phone base setup

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Install Termux, Termux:API, Termux:Boot, Termux:Widget, Termux:Tasker from `F-Droid` | All from the same source, same signature | None | Base apps |
| Turn on Developer options, then Disable child process restrictions | Android 14 or later toggle | None | No random signal 9 kills |
| Set Termux and Termux:API battery to Unrestricted | Settings, Apps | None | Android does not freeze Termux |
| Install packages and wake lock | Commands below | Termux | Toolchain ready |
| Start sshd, set password and key | `sshd` on 8022 | Packages | Laptop can log in |
| Install Tailscale, join tailnet | Section 4 | None | `phone` reachable from `fedora` |
| Probe sensors | `termux-battery-status`, list readable thermal zones | Termux:API | Know which temps we can read |
| Check CPU features | `grep` for i8mm and dotprod | None | Decide Q4_0 test |
| Turn on Custom Charging Mode 80 percent | Nothing OS Battery health | None | Battery lasts |

Commands:

```bash
termux-setup-storage
pkg update -y && pkg upgrade -y
pkg install -y git cmake clang make python golang openssh termux-api termux-services tmux jq curl wget libcurl rust binutils sqlite
termux-wake-lock
passwd
sshd
whoami
termux-battery-status
for z in /sys/class/thermal/thermal_zone*; do echo "$z $(cat $z/type 2>/dev/null) $(cat $z/temp 2>/dev/null)"; done
grep -o -E 'i8mm|asimddp|sve2|bf16' /proc/cpuinfo | sort -u
```

From the laptop after Tailscale is on:

```bash
ssh-copy-id -p 8022 USER@phone
ssh -p 8022 USER@phone
```

Replace `USER` with the output of `whoami` on the phone.

### P1 Inference and benchmark

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Build llama.cpp | clang, cmake | P0 | `llama-server`, `llama-bench` |
| Download Qwen3 1.7B in Q5_K_M, Q4_0, Q8_0 | `huggingface_hub` | P0 | Three test files |
| Benchmark threads 2, 3, 4, 6 for each quant | `llama-bench` | Build | Tokens per second table |
| Benchmark with virtual RAM on and off | Nothing OS setting | Build | Pick setting |
| Run 30 question Code Mode eval per quant | `eval_codemode.py` | P4 stub generator (simple version shipped in P1) | Pick quant by accuracy and speed |
| Install `llama-swap`, write aliases | Go build or release binary for arm64 | Build | One model in RAM, swap by alias |
| 30 minute thermal run | Phone on stand with fan | All above | See where temperature settles |

Commands:

```bash
git clone https://github.com/ggml-org/llama.cpp ~/llama.cpp
cd ~/llama.cpp
cmake -B build
cmake --build build --config Release -j 4
pip install -U huggingface_hub
mkdir -p ~/models
hf download unsloth/Qwen3-1.7B-GGUF Qwen3-1.7B-Q5_K_M.gguf --local-dir ~/models
hf download unsloth/Qwen3-1.7B-GGUF Qwen3-1.7B-Q4_0.gguf --local-dir ~/models
hf download unsloth/Qwen3-1.7B-GGUF Qwen3-1.7B-Q8_0.gguf --local-dir ~/models
./build/bin/llama-bench -m ~/models/Qwen3-1.7B-Q5_K_M.gguf -t 2,3,4,6 -p 512 -n 128
./build/bin/llama-bench -m ~/models/Qwen3-1.7B-Q4_0.gguf -t 2,3,4,6 -p 512 -n 128
./build/bin/llama-bench -m ~/models/Qwen3-1.7B-Q8_0.gguf -t 2,3,4,6 -p 512 -n 128
```

Check the file names on the Hugging Face page before running `hf download`, as repo file names can change.

Server command the config will use:

```bash
./build/bin/llama-server -m ~/models/Qwen3-1.7B-Q5_K_M.gguf --host 127.0.0.1 --port 8081 -t 2 -c 8192 --parallel 2 -fa on -ctk q8_0 -ctv q8_0 --jinja
```

### P2 Guardian (Go)

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Sensor reader | Battery JSON, thermal zones, `/proc/meminfo`, `/proc/loadavg` | P0 probe | One snapshot every 5 s |
| State machine with hysteresis | `thermal.yaml` | Sensor reader | States from Section 3 |
| Process control | SIGSTOP and SIGCONT by service name and priority | `termux-services` | Pause without killing |
| Thread control | Restart `llama-server` through `llama-swap` with new `-t` only when idle | P1 | Cooler at WARM |
| Ride detection | Plug state plus MacroDroid trigger file | Termux:Tasker | Auto RIDE mode |
| Alerts | Discord webhook and ntfy topic, per state cooldown | Config | You hear about every state change once |
| Status API | `GET /status` on 7700, JSON | All above | Router and widgets read it |
| Heartbeat | Every 60 s to cloud node and healthchecks.io | Network | Someone notices if the phone dies |

### P3 Router and queue

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| OpenAI compatible endpoint | FastAPI, httpx, streaming support | P1 | Same API for every client |
| Priority queue, 4 levels, aging | Low priority jobs gain priority after waiting 5 minutes | Endpoint | No starvation |
| Admission control from guardian state | Token caps per state | P2 | Respect heat |
| Failover | `failover.yaml` order: phone, cloud, fedora. Health checks every 10 s | P2 | Requests never just fail |
| Per alias routing | `arundhati`, `trader`, `coder`, `embed` | `llama-swap` | Right model per job |
| Metrics | Queue depth, tokens per second, latency per priority, in SQLite | Endpoint | See bottlenecks |

### P4 Code Mode core

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| QuickJS build spike (1 day) | `pip install quickjs` in Termux, else source build | P0 | Decide default runtime |
| Catalog loader and validator | Pydantic schema for `tools.yaml` | None | Bad YAML fails at start |
| Tool selector | Keyword plus embedding top K | `embed` alias | Small prompts |
| Stub generator | JS and Python stub styles | Catalog | Under 600 tokens |
| Static validator | Parse script, block unknown tools, block banned syntax | Stubs | Catch bad code early |
| Runtimes | QuickJS runner and Python process pool | Spike | Run scripts with limits |
| Bridge | Async host side tool runner with `tools.all` | Runtimes | Parallel calls |
| Policy engine | Side effect class, approval, rate limit, thermal gate | Catalog, P2 | Safety |
| Approval flow | Discord buttons, 5 minute timeout, default deny | Notify tool | You stay in control |
| Repair loop | One retry with error text | Runtimes | Higher success rate |
| Audit and dataset log | SQLite plus daily push to private HF dataset | All above | Fine tune data later |
| Eval set | 100 tasks with expected tool calls and results | All above | Measure each model swap |

### P5 Tools wave 1

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| `phone.*` | Termux:API wrappers | P0 | Battery, notify, location, clipboard, TTS |
| `notify.*` | Discord, ntfy | Config | Alerts and messages |
| `memory.*` | Postgres plus pgvector on Supabase or the laptop (as Arundhati uses), local SQLite cache on phone | Arundhati memory layer | Shared memory |
| `time.*`, `math.*`, `text.*` | Pure Python | None | Basics |
| `web.fetch`, `web.search` | httpx, SearXNG on cloud or laptop | None | Light web |
| `laptop.*` | Hands agent (Section 8) | Tailscale | Arundhati controls the laptop |

### P6 Trading brain

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Kite WebSocket stream on phone | Access token from your daily login | P0 | Live ticks from any IP |
| Tick store | SQLite with 1 minute bars, rolling 30 days | Stream | Local features |
| Feature pipeline | RSI, VWAP, ATR, OI change, spreads, session info | Tick store | Model inputs |
| Signal job | `trader` alias every bar close for each market in `markets.yaml` | Features, P3 | Signals with reasons |
| Proposal flow | Signal to `trade.propose_order` to order gateway | Order gateway (P9 or laptop) | No order leaves the phone |
| Signal log | Every signal, reason and later outcome | All above | Training data and judge input |
| Paper mode first | Gateway simulates fills for the 2 to 3 month paper period you planned | Gateway | Safe start |

### P7 MCP adapter

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Stdio and streamable HTTP clients | MCP Python SDK | P4 | Connect any server |
| Generator to `tools.generated.yaml` | Default side effect `write_remote` | Client | No hand written schemas |
| Remote MCP hosting on laptop or cloud | Node runtime there | Tailscale | Phone stays light |
| Day one servers | Your pick from `MCP_CATALOG.md` | Generator | Real integrations |

### P8 layerFourth on phone

Detailed in `LAYERFOURTH_UPGRADE_PLAN.md`. Phone specific tasks:

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Backend switch to OpenAI compatible router | Upgrade plan U1 | P3 | No Ollama needed on phone |
| Mode A: proot Debian Chromium | `proot-distro install debian`, Chromium, Termux:X11 for headed debug | P0 | Desktop browser |
| Mode B: phone Chrome over CDP | Wireless debugging to localhost, `adb forward tcp:9222 localabstract:chrome_devtools_remote` | P0 | Light real browser |
| Job worker at priority 3 | Router queue | P3 | Runs only when cool and idle |

### P9 Cloud node (optional)

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Oracle signup and A1 VM, 2 OCPU, 12 GB | Card verification, retry script for capacity | None | Always on node |
| Reserved public IP | Check Oracle pricing for reserved IPs in your account | VM | Static IP for Kite |
| Register static IP in Kite developer console | Kite rules | IP | Orders allowed |
| Tailscale, `llama-server`, router fallback | Same configs as phone | VM | Brain during rides |
| Order gateway | Go risk engine from Tradewise | Kite IP | Only place orders leave |
| Heartbeat watcher | Alerts if phone or laptop heartbeats stop | Tailscale | Dead node detection |
| Opus judge | Claude CLI on your subscription | VM | Judge signals daily |

### P10 Ops and soak

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| `termux-services` for each process | `run` scripts | All | Auto restart |
| Termux:Boot script | Wake lock, sshd, enable services | Services | Survives reboot |
| Widgets | 4 buttons | Services | One tap control |
| Log rotation | `svlogd` limits | Services | Storage stays free |
| 72 hour soak | Docked, mixed load, one ride in between | All | Find leaks and thermal loops |
| Model swap drill | Replace `arundhati` alias GGUF, rerun eval | P4 eval | Proof that custom models drop in |

## 12. Path to Completion

### How to start

1. Do P0 by hand today. It is mostly settings and the commands above. Send me the outputs of `termux-battery-status`, the thermal zone loop and the `grep` on `/proc/cpuinfo`.
2. I then send the full `phone_node/` zip for P1 to P5 together, since they depend on each other.

### How to test each phase

| Phase | Test | Pass when |
|---|---|---|
| P0 | `ssh -p 8022 USER@phone` from the laptop, `termux-battery-status` runs | Login works, JSON prints |
| P1 | `llama-bench` table, eval score | Chosen quant reaches at least 10 tokens per second writing and at least 70 percent on the eval |
| P2 | `pytest` on the state machine with fake sensor data, then heat test by running long prompts | Every state is entered and left at the right temps, processes pause and resume, alerts arrive once |
| P3 | Load test with 4 priority levels, kill `llama-server` mid test | Priority 1 latency stays low, failover kicks in within 15 s |
| P4 | Sandbox escape test set, eval set, approval timeout test | Zero escapes, eval at least 70 percent, unapproved `comm` calls are denied |
| P5 | One integration test per tool group | All green |
| P6 | Replay one recorded market day through the pipeline | Same signals on replay, zero orders from the phone |
| P7 | Connect 3 MCP servers, call each from a script | Generated YAML valid, calls logged |
| P8 | layerFourth suite plus 10 live jobs on the phone | Jobs finish, no thermal CRITICAL |
| P9 | Unplug the phone during market hours | Signals keep coming from the cloud node |
| P10 | 72 hour soak report | No crash loops, RAM stable, no state flapping |

### How to move between phases

1. A phase is done only when its pass rule is met and its tests are in `tests/`.
2. Commit after each phase with a short message.
3. P6 never moves to live orders until the paper period is over and you say so.

### How to finish

1. All phases pass. The soak report is clean.
2. Swap in your custom `arundhati` and `trader` GGUFs by editing `models.yaml` and rerun the eval.
3. Tag the release in the Arundhati repo.

## 13. Risks

| Risk | Effect | Mitigation |
|---|---|---|
| Android update resets the child process toggle | Random kills | Guardian checks the setting through Shizuku if installed and alerts you |
| Nothing OS charge cap fails | Battery wear | OVERCHARGE alert |
| Phone heat in summer | Long CRITICAL periods | Fan, failover, lower threads |
| Oracle capacity or signup failure | No cloud node | Laptop becomes fallback and order host |
| 1.7B writes broken scripts | Failed tasks | Small tool subsets, repair loop, eval driven prompt changes, later fine tune on audit logs |
| Kite token expires daily | Stream stops | Morning login reminder on Discord, stream waits for the new token |
| Phone stolen or lost on a ride | Keys exposed | Secrets encrypted at rest with a key on the laptop, Tailscale node can be removed in one click |
