# Implement end to end

Do the steps in order. Each step ends with a check. Do not move on until the check passes.

Paths used below:

| Name | Value |
|---|---|
| Repo on laptop | `~/projects/Arundhati` |
| This folder on laptop | `~/projects/Arundhati/phone_node` |
| This folder on phone | `~/Arundhati/phone_node` |

## Part A. Put the code in the repo (laptop)

```bash
cd ~/projects/Arundhati
unzip ~/Downloads/phone_node.zip -d .
cd phone_node
pip install --user -r requirements.txt
python3 -m pytest -q
(cd guardian && go test ./...)
```

Check: `60 passed` and `ok guardian`.

Commit:

```bash
cd ~/projects/Arundhati
git add phone_node
git commit -m "add phone node"
git push
```

## Part B. Phone settings (by hand, 10 minutes)

1. Install from F Droid: Termux, Termux:API, Termux:Boot, Termux:Widget, Termux:Tasker. All five must come from F Droid.
2. Settings, About phone, tap Build number 7 times. Then Developer options, turn on **Disable child process restrictions**.
3. Settings, Apps, Termux, Battery: **Unrestricted**. Same for Termux:API and Termux:Boot.
4. Settings, Battery, Battery health, **Custom Charging Mode** on, limit 80 percent.
5. Open Termux:Boot once so Android registers it.
6. Install Tailscale from the Play Store. Sign in with GitHub (`amareshhebbar`). In the Tailscale admin page rename the machine to `phone` and disable key expiry for `phone` and `fedora`. Turn on MagicDNS in the DNS tab.
7. Optional: in Settings, turn off the 2 GB virtual RAM. Benchmark both ways later.

Check: in the Tailscale admin page both `fedora` and `phone` show Connected.

## Part C. Termux base and SSH (phone)

In Termux:

```bash
termux-setup-storage
pkg update -y && pkg install -y git openssh
passwd
sshd
whoami
```

From the laptop (replace USER with the `whoami` output):

```bash
ssh-copy-id -p 8022 USER@phone
ssh -p 8022 USER@phone
```

Check: you get a Termux shell from the laptop. Do the rest over SSH.

## Part D. Install the phone node (phone, over SSH)

```bash
mkdir -p ~/Arundhati
git clone https://github.com/amareshhebbar/Arundhati ~/Arundhati_repo
ln -s ~/Arundhati_repo/phone_node ~/Arundhati/phone_node
cd ~/Arundhati/phone_node
bash scripts/install_termux.sh
```

This takes 30 to 60 minutes the first time (pydantic core and llama.cpp compile). If pip fails on pydantic core, run:

```bash
export ANDROID_API_LEVEL=$(getprop ro.build.version.sdk)
pip install pydantic-core --no-binary :all:
pip install -r requirements.txt
```

Check:

```bash
python -m pnode.cli check
./bin/guardian -config config/guardian.json -once
ls ~/llama.cpp/build/bin/llama-server bin/llama-swap
```

`check` must show `impl_without_spec: []`. The guardian must print a JSON status with your real battery temperature.

## Part E. Secrets (phone)

Edit `config/secrets.env`:

| Key | How to get it |
|---|---|
| `DISCORD_WEBHOOK` | Discord channel settings, Integrations, Webhooks, New webhook, Copy URL |
| `NTFY_TOPIC` | Any long random name. Install the ntfy app on your Oppo and subscribe to it |
| `ROUTER_TOKEN` | `python -c "import secrets;print(secrets.token_urlsafe(32))"` |
| `HANDS_TOKEN` | Same command again, a different value. Same value goes on the laptop |
| `LAPTOP_MAC` | On the laptop: `ip link` and copy the wired or WiFi MAC |
| `KITE_API_KEY`, `KITE_API_SECRET` | Kite developer console |
| `HEARTBEAT_URLS` | healthchecks.io free check ping URL |
| `GATEWAY_URL` | Leave empty for local paper mode. Set to `http://cloud:8000` once the cloud node exists |

Check: `grep -c = config/secrets.env` shows your filled lines.

## Part F. Models and benchmark (phone)

```bash
QUANTS="Q5_K_M Q4_0 Q8_0" bash scripts/fetch_models.sh
bash scripts/bench.sh
```

Put the phone on a stand with a fan while it runs. Read the table:

1. Pick the thread count with the highest `tg128` (writing speed). Usually 2 or 3.
2. Pick the quant: Q5_K_M unless Q4_0 is much faster (it is, if the first line shows `i8mm`) and the eval in Part K stays above 70 percent.

Edit `config/llama-swap.yaml`: model file name and `-t`. Then:

```bash
sed "s#\${HOME}#$HOME#g" config/llama-swap.yaml > data/llama-swap.yaml
```

Check: `tg128` is at least 10 tokens per second for your choice.

## Part G. Start services (phone)

Close Termux fully (swipe it away and stop it in the notification) and open it again. `termux-services` starts its supervisor on shell start.

```bash
cd ~/Arundhati/phone_node
sv up guardian
sv up llamaswap
sv up router
sleep 20
sv status guardian llamaswap router
curl -s localhost:7700/status | jq
curl -s localhost:8000/health | jq
curl -s localhost:8000/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"arundhati","messages":[{"role":"user","content":"Say hi in 5 words /no_think"}],"max_tokens":40}' | jq -r '.choices[0].message.content'
```

Check: all three `run`, guardian shows a real state, the chat call answers.

If `llama-swap` did not build (step 7b): edit `config/failover.yaml`, keep the phone target on `http://127.0.0.1:8080`, and run `llama-server` itself as the `llamaswap` service by changing `services/llamaswap/run` (and the copy in `$PREFIX/var/service/llamaswap/run`) to:

```bash
exec $HOME/llama.cpp/build/bin/llama-server --host 127.0.0.1 --port 8080 -m $HOME/models/Qwen3-1.7B-Q5_K_M.gguf -t 2 -c 8192 --parallel 2 -fa on -ctk q8_0 -ctv q8_0 --jinja
```

## Part H. First Code Mode task (phone)

```bash
python -m pnode.cli run "check the phone battery and tell me the temperature"
python -m pnode.cli run "what time is it and is MCX open"
python -m pnode.cli run "send me a discord message saying the phone node is live"
```

Check: each prints `"ok": true`. The third one sends the Discord message.

## Part I. Laptop hands (laptop)

```bash
cd ~/projects/Arundhati/phone_node
cp config/secrets.env.example config/secrets.env
nano config/secrets.env
bash scripts/install_fedora_hands.sh
```

Put the same `HANDS_TOKEN` as on the phone. For mouse and keyboard on Wayland: `sudo systemctl enable --now ydotool` (or run `ydotoold` once).

From the phone:

```bash
set -a; . config/secrets.env; set +a
curl -s -H "Authorization: Bearer $HANDS_TOKEN" http://fedora:7800/status | jq
python -m pnode.cli run "is my laptop online and what is its cpu load"
python -m pnode.cli run "run git status in ~/projects/Arundhati on the laptop"
python -m pnode.cli run "run make build in ~/projects on the laptop"
```

Check: the first two answer. The third sends a Discord approval request because `make` is tier 2.

Approve from the phone:

```bash
python -m pnode.cli approve
python -m pnode.cli approve ID
```

Or wire Discord. In Arundhati's Discord bot on message:

```python
import sys
sys.path.insert(0, "phone_node")
from pnode.integrations.arundhati_client import handle_discord_command
res = await handle_discord_command(message.content)
if res is not None:
    await message.reply(str(res)[:1900])
```

Set `PN_ROUTER_URL=http://phone:8000` and `ROUTER_TOKEN` in Arundhati's env.

## Part J. Point Arundhati at the phone brain (laptop)

In Arundhati, replace the Ollama or local model base URL with the router:

| Setting | Value |
|---|---|
| OpenAI base URL | `http://phone:8000/v1` |
| API key | the `ROUTER_TOKEN` |
| Model name | `arundhati` |
| Extra header | `X-Priority: chat` |

For tool work call `arundhati_client.task(text)` instead of your own tool loop.

Check: a Discord message to Arundhati is answered and `curl -s phone:8000/codemode/runs -H "Authorization: Bearer $ROUTER_TOKEN"` lists the run.

## Part K. Model eval (phone)

```bash
python -m pnode.cli eval
cat data/eval_report.json | jq '.summary'
```

The eval uses mocked tool results, so nothing real is touched. It measures if the model writes valid code that calls the right tools.

Check: `score_pct` at least 70. If lower, try Q8_0, lower `max_tools` to 12, or set `codemode.runtime: python` in `config/node.yaml` and compare.

## Part L. Trading on the phone (paper)

1. In `config/markets.yaml` set the right `kite_symbol` and `instrument_token` for each contract. Get tokens from the Kite instruments dump:

```bash
curl -s https://api.kite.trade/instruments/MCX | grep -E 'CRUDEOIL|GOLDM|SILVERM' | grep FUT | head
```

2. Daily login (each morning):

```bash
python -m pnode.cli kite-login
```

Open the printed URL, log in, copy `request_token` from the redirect URL, then:

```bash
python -m pnode.cli kite-login REQUEST_TOKEN
python -m pnode.cli check
```

3. Start:

```bash
sv up kitestream
sv up trader
sleep 600
python -m pnode.cli run "show the last 5 trading signals" --agent TR
python -m pnode.cli run "show my paper trading profit and loss" --agent TR
```

Check: `market.stream_status` shows `live` in market hours. Signals appear every `signal_every_s`. Proposals are `paper_filled`. No real order is placed. `trading.mode` stays `paper` for your 2 to 3 month paper period.

## Part M. Boot and widgets (phone)

Reboot the phone. Wait 2 minutes. From the laptop:

```bash
ssh -p 8022 USER@phone 'sv status guardian llamaswap router'
```

Add Termux:Widget to the home screen. You get `status`, `ride`, `dock`, `restart_all`.

Check: services are up after reboot without touching the phone.

## Part N. Ride test

1. Unplug the phone. Within 10 seconds the guardian moves to RIDE and Discord gets one message.
2. `curl -s localhost:7700/status | jq '.paused'` lists `llamaswap` and `trader`. `kitestream` keeps running.
3. Chat requests now fail over to `cloud` or `fedora` (or fail if neither runs a model).
4. Plug in. After 2 minutes the state goes back and services resume.

For a ride with the phone plugged into a bike charger, tap the `ride` widget before you leave and `dock` when you are back.

## Part O. MCP servers

1. Copy what you want from `examples:` into `servers:` in `config/mcp.yaml`.
2. Run:

```bash
python -m pnode.cli mcp-sync
cat config/tools.generated.yaml | head -40
sv restart router
```

Node based servers (anything started with `npx`) are best run on the laptop or cloud with an HTTP transport, then added here with `transport: http` and `url`.

Check: a task that needs the new tool works, for example `python -m pnode.cli run "use github to list my open pull requests"`.

## Part P. Cloud node (optional, Oracle ARM)

1. Create an Oracle Cloud account. Create a VM: Ampere A1, 2 OCPU, 12 GB, Ubuntu 24.04. Reserve its public IP.
2. On the VM:

```bash
git clone https://github.com/amareshhebbar/Arundhati
cd Arundhati/phone_node
bash cloud/install_cloud.sh
nano config/secrets.env
sudo systemctl restart pnode-router
```

3. Register the printed public IP as the static IP in the Kite developer console.
4. On the phone set `GATEWAY_URL=http://cloud:8000` and `GATEWAY_TOKEN` equal to the cloud `ROUTER_TOKEN`. Restart `trader`.

Check: unplug the phone during market hours. Chat answers come with `"x_node": "cloud"`.

## Part Q. Day 2 operations

| Task | Command |
|---|---|
| Logs | `tail -f $PREFIX/var/service/router/log/main/current` |
| Restart all | `widget/restart_all.sh` or the widget |
| Swap model | edit `config/llama-swap.yaml`, regenerate `data/llama-swap.yaml`, `sv restart llamaswap`, run `pnode.cli eval` |
| Recent runs | `curl -s localhost:8000/codemode/runs | jq` |
| Kill trading | `python -m pnode.cli run "halt all trading now" --agent TR` |
| Dataset for fine tune | `data/codemode_dataset.jsonl` |
