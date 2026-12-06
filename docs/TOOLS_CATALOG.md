# Arundhati and Trading AI: Tools Catalog

This is the full candidate list. Mark each line keep or drop, and I build `tools.yaml` from what you keep.

## Legend

Side effect:

| Code | Meaning |
|---|---|
| R | Read only |
| WL | Writes local data on the node |
| WR | Writes to a remote service |
| C | Sends a message, mail or call to a person |
| S | Runs a system action on a machine |
| M | Money: orders, payments, transfers |

Approval: `no` never asks, `1st` asks the first time for each new target, `yes` asks every time, `blk` blocked for the AI.

Host: `P` phone, `L` laptop, `C` cloud node, `A` any.

Agent: `AR` Arundhati, `TR` trading AI, `both`.

Total in this file: 403 tools in 30 groups.

## 1. phone: device and Termux:API (24)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `phone.battery` | Charge, temp, plug state, health | R | no | P | both |
| `phone.thermal` | All readable thermal zones | R | no | P | both |
| `phone.memory` | Free RAM, swap, top processes | R | no | P | both |
| `phone.storage` | Free storage per mount | R | no | P | AR |
| `phone.network` | WiFi or mobile, signal, Tailscale up | R | no | P | both |
| `phone.location` | GPS fix | R | 1st | P | AR |
| `phone.notify` | Local Android notification | WL | no | P | AR |
| `phone.toast` | Short popup on screen | WL | no | P | AR |
| `phone.vibrate` | Vibrate pattern | WL | no | P | AR |
| `phone.tts` | Speak text out loud | WL | no | P | AR |
| `phone.stt` | One shot speech to text | R | 1st | P | AR |
| `phone.clipboard_get` | Read clipboard | R | 1st | P | AR |
| `phone.clipboard_set` | Write clipboard | WL | no | P | AR |
| `phone.torch` | Torch on or off | WL | no | P | AR |
| `phone.volume` | Get or set volume | WL | no | P | AR |
| `phone.brightness` | Set brightness | WL | no | P | AR |
| `phone.camera_photo` | Take a photo | R | yes | P | AR |
| `phone.sms_list` | Read recent SMS (OTP and bank alerts) | R | 1st | P | AR |
| `phone.sms_send` | Send SMS | C | yes | P | AR |
| `phone.call_log` | Recent calls | R | 1st | P | AR |
| `phone.contacts` | Search contacts | R | 1st | P | AR |
| `phone.sensors` | Accelerometer, light, proximity | R | no | P | AR |
| `phone.wifi_scan` | Nearby networks | R | no | P | AR |
| `phone.wake_lock` | Hold or release wake lock | S | no | P | AR |

## 2. guardian: node health and control (14)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `guardian.status` | Current state, temps, queue load | R | no | P | both |
| `guardian.history` | State changes over a time window | R | no | P | both |
| `guardian.set_mode` | Force ride, dock, eco | S | 1st | P | AR |
| `guardian.pause_service` | SIGSTOP a service | S | 1st | P | AR |
| `guardian.resume_service` | SIGCONT a service | S | no | P | AR |
| `guardian.restart_service` | Restart a service | S | 1st | P | AR |
| `guardian.set_threads` | Change model threads | S | no | P | AR |
| `guardian.thresholds_get` | Read thermal limits | R | no | P | AR |
| `guardian.thresholds_set` | Change thermal limits | S | yes | P | AR |
| `guardian.node_list` | All nodes with health | R | no | A | both |
| `guardian.failover_target` | Which node serves now | R | no | A | both |
| `guardian.heartbeat_check` | Last heartbeat of each node | R | no | C | AR |
| `guardian.logs_tail` | Last N lines of a service log | R | no | A | AR |
| `guardian.disk_cleanup` | Rotate logs, clear caches | S | 1st | A | AR |

## 3. llm: model control (12)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `llm.ask` | Sub call to a model alias (for summaries inside scripts) | R | no | A | both |
| `llm.classify` | Pick a label from a list | R | no | A | both |
| `llm.extract_json` | Text to JSON with a schema | R | no | A | both |
| `llm.summarize` | Summary with a length cap | R | no | A | both |
| `llm.embed` | Embedding vector | R | no | A | both |
| `llm.rerank` | Rerank passages | R | no | L C | both |
| `llm.models` | List loaded and available aliases | R | no | A | AR |
| `llm.load` | Load an alias in `llama-swap` | S | no | A | AR |
| `llm.unload` | Unload a model | S | no | A | AR |
| `llm.bench` | Quick speed test | S | 1st | A | AR |
| `llm.opus_judge` | Ask Opus through the Claude CLI | WR | 1st | L C | both |
| `llm.token_count` | Count tokens of text | R | no | A | both |

## 4. memory: Arundhati memory layers (16)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `memory.search` | Hybrid search over long term memory | R | no | A | both |
| `memory.add` | Store a fact with source | WL | no | A | AR |
| `memory.update` | Change a stored fact | WL | no | A | AR |
| `memory.forget` | Delete a fact | WL | 1st | A | AR |
| `memory.context_get` | Read the context file | R | no | A | AR |
| `memory.context_set` | Update the context file | WL | no | A | AR |
| `memory.vars_get` | Read live variables table | R | no | A | both |
| `memory.vars_set` | Write live variable | WL | no | A | both |
| `memory.file_index_search` | Find files by meaning | R | no | L | AR |
| `memory.timeline` | What happened in a time range | R | no | A | AR |
| `memory.conversation_get` | Past conversation turns | R | no | A | AR |
| `memory.persona_get` | Read persona file | R | no | A | AR |
| `memory.persona_set_trait` | Update a persona trait | WL | no | A | AR |
| `memory.profile_get` | Read owner profile | R | no | A | AR |
| `memory.backup_now` | Encrypted Supabase backup | WR | no | L C | AR |
| `memory.stats` | Sizes and counts | R | no | A | AR |

## 5. people: people system (12)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `people.find` | Find a person by name or role | R | no | A | AR |
| `people.get` | Full card: role, channel, schedule, disclosure rules | R | no | A | AR |
| `people.add` | New person | WL | 1st | A | AR |
| `people.update` | Change a person | WL | no | A | AR |
| `people.tasks` | Open tasks with a person | R | no | A | AR |
| `people.task_add` | Add a task for or from a person | WL | no | A | AR |
| `people.task_done` | Close a task | WL | no | A | AR |
| `people.disclosure_check` | What may be told to this person | R | no | A | AR |
| `people.notify_schedule` | When to contact a person | R | no | A | AR |
| `people.last_contact` | Last message to and from | R | no | A | AR |
| `people.followups_due` | Who needs a follow up now | R | no | A | AR |
| `people.log_interaction` | Store a summary of a conversation | WL | no | A | AR |

## 6. notify and comms (18)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `notify.discord` | Message to your private channel | C | no | A | both |
| `notify.discord_dm` | DM to you | C | no | A | both |
| `notify.discord_buttons` | Message with Approve and Reject | C | no | A | both |
| `notify.ntfy` | Push through ntfy | C | no | A | both |
| `notify.critical` | Discord plus ntfy plus phone vibrate | C | no | A | both |
| `comms.email_send` | Send email as Arundhati | C | yes | L C | AR |
| `comms.email_draft` | Create draft only | WR | no | L C | AR |
| `comms.email_search` | Search mail | R | no | L C | AR |
| `comms.email_read` | Read one thread | R | no | L C | AR |
| `comms.email_reply` | Reply to a thread | C | yes | L C | AR |
| `comms.call_schedule` | Schedule an update call | WL | no | L | AR |
| `comms.call_now` | Call you through Asterisk | C | no | L | AR |
| `comms.call_person` | Call another person | C | yes | L | AR |
| `comms.voicemail_list` | List voicemails | R | no | L | AR |
| `comms.transcribe` | Transcribe audio file | R | no | L C | AR |
| `comms.discord_read` | Read recent channel messages | R | no | A | AR |
| `comms.whatsapp_send` | Later phase | C | yes | C | AR |
| `comms.telegram_send` | Optional channel | C | no | A | AR |

## 7. calendar and tasks (14)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `calendar.list` | Events in a range | R | no | A | AR |
| `calendar.free_slots` | Free time | R | no | A | AR |
| `calendar.create` | New event | WR | 1st | A | AR |
| `calendar.update` | Move or edit | WR | 1st | A | AR |
| `calendar.delete` | Delete event | WR | yes | A | AR |
| `calendar.invite` | Invite a person | C | yes | A | AR |
| `tasks.list` | Your to do list | R | no | A | AR |
| `tasks.add` | Add a task | WL | no | A | AR |
| `tasks.done` | Complete a task | WL | no | A | AR |
| `tasks.due_today` | Tasks due today | R | no | A | AR |
| `reminder.set` | One time reminder | WL | no | A | AR |
| `reminder.recurring` | Repeating reminder | WL | no | A | AR |
| `reminder.list` | All reminders | R | no | A | AR |
| `reminder.cancel` | Remove reminder | WL | no | A | AR |

## 8. laptop: hands agent (22)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `laptop.status` | Online, load, battery, temps | R | no | L | AR |
| `laptop.wake` | Wake on LAN from the phone | S | no | P | AR |
| `laptop.exec` | Run a command (tier rules apply) | S | tier | L | AR |
| `laptop.exec_bg` | Start a long job | S | tier | L | AR |
| `laptop.job_status` | Check a background job | R | no | L | AR |
| `laptop.kill` | Stop a process | S | 1st | L | AR |
| `laptop.ps` | Process list | R | no | L | AR |
| `laptop.read_file` | Read a file | R | no | L | AR |
| `laptop.write_file` | Write a file | WL | 1st | L | AR |
| `laptop.list_dir` | List a folder | R | no | L | AR |
| `laptop.find_files` | Find by name or content | R | no | L | AR |
| `laptop.send_file` | Send a file to Discord or phone | C | 1st | L | AR |
| `laptop.screenshot` | Screenshot | R | no | L | AR |
| `laptop.screen_describe` | Screenshot plus vision summary | R | no | L | AR |
| `laptop.mouse` | Move, click, drag | S | 1st | L | AR |
| `laptop.keyboard` | Type, hotkeys | S | 1st | L | AR |
| `laptop.open_app` | Launch an app | S | no | L | AR |
| `laptop.open_url` | Open a URL in the browser | S | no | L | AR |
| `laptop.project_run` | Run a known project by name | S | 1st | L | AR |
| `laptop.gpu_status` | GPU temp and use | R | no | L | AR |
| `laptop.shutdown_request` | Night shutdown flow with countdown | S | yes | L | AR |
| `laptop.lock` | Lock screen | S | no | L | AR |

## 9. shell and files on the current node (10)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `shell.run` | Run a command on this node (tier rules) | S | tier | A | AR |
| `files.read` | Read text file | R | no | A | both |
| `files.write` | Write text file in the work folder | WL | no | A | both |
| `files.list` | List folder | R | no | A | both |
| `files.delete` | Delete in work folder | WL | 1st | A | AR |
| `files.zip` | Zip a folder | WL | no | A | AR |
| `files.unzip` | Unzip | WL | no | A | AR |
| `files.hash` | File hash | R | no | A | AR |
| `files.convert` | Doc conversion through pandoc or markitdown | WL | no | L C | AR |
| `files.pdf_text` | PDF to text | R | no | A | AR |

## 10. web: light web access (14)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `web.search` | SearXNG search | R | no | A | both |
| `web.fetch` | Fetch a page as clean text | R | no | A | both |
| `web.fetch_json` | Fetch JSON API | R | no | A | both |
| `web.links` | Links on a page | R | no | A | AR |
| `web.rss` | Read a feed | R | no | A | both |
| `web.news` | News search with dates | R | no | A | both |
| `web.wiki` | Wikipedia summary | R | no | A | AR |
| `web.youtube_transcript` | Video transcript | R | no | L C | AR |
| `web.screenshot` | Page screenshot | R | no | L C | AR |
| `web.download` | Download a file to the work folder | WL | 1st | A | AR |
| `web.check_url` | Is a link alive | R | no | A | AR |
| `web.weather` | Weather for a place | R | no | A | AR |
| `web.translate` | Translate text | R | no | A | AR |
| `web.post` | POST to a URL | WR | yes | A | AR |

## 11. lf: layerFourth (9)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `lf.search` | Deep research job | R | no | A | both |
| `lf.extract` | Extract with a schema | R | no | A | both |
| `lf.crawl` | Crawl with rules | R | 1st | L C | AR |
| `lf.watch` | Watch a page for changes | WL | no | A | both |
| `lf.ask` | Ask core memory | R | no | A | both |
| `lf.job_status` | Job status | R | no | A | both |
| `lf.cancel` | Cancel job | WL | no | A | both |
| `lf.memory_search` | Search scraped memory | R | no | A | both |
| `lf.memory_forget` | Remove a source | WL | 1st | A | AR |

## 12. market: read only market data (24)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `market.quote` | LTP, bid, ask, volume | R | no | A | TR |
| `market.quotes` | Batch quotes | R | no | A | TR |
| `market.ohlc` | Bars for a timeframe | R | no | A | TR |
| `market.history` | Historical bars | R | no | A | TR |
| `market.depth` | Order book depth | R | no | A | TR |
| `market.option_chain` | Chain with OI and IV | R | no | A | TR |
| `market.greeks` | Option greeks | R | no | A | TR |
| `market.iv_rank` | IV rank and percentile | R | no | A | TR |
| `market.oi_change` | OI build up | R | no | A | TR |
| `market.instruments` | Search instruments | R | no | A | TR |
| `market.expiry_list` | Upcoming expiries | R | no | A | TR |
| `market.session` | Market open, close, holidays | R | no | A | both |
| `market.circuit_limits` | Upper and lower limits | R | no | A | TR |
| `market.margin_calc` | Margin for a basket | R | no | A | TR |
| `market.brokerage_calc` | Charges for a trade | R | no | A | TR |
| `market.fx` | USD INR and other rates | R | no | A | TR |
| `market.global_cues` | US futures, crude, gold spot, DXY | R | no | A | TR |
| `market.crypto_quote` | Crypto prices | R | no | A | TR |
| `market.us_quote` | US stock quotes (Alpaca data) | R | no | A | TR |
| `market.econ_calendar` | Macro events | R | no | A | TR |
| `market.news_for` | News for an instrument | R | no | A | TR |
| `market.sentiment` | News sentiment score | R | no | A | TR |
| `market.stream_status` | Kite WebSocket health | R | no | P C | TR |
| `market.token_status` | Is today's Kite token valid | R | no | A | both |

## 13. ta: indicators and features (20)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `ta.rsi` | RSI | R | no | A | TR |
| `ta.ema` | EMA | R | no | A | TR |
| `ta.sma` | SMA | R | no | A | TR |
| `ta.vwap` | VWAP | R | no | A | TR |
| `ta.atr` | ATR | R | no | A | TR |
| `ta.macd` | MACD | R | no | A | TR |
| `ta.bollinger` | Bands | R | no | A | TR |
| `ta.supertrend` | Supertrend | R | no | A | TR |
| `ta.adx` | ADX | R | no | A | TR |
| `ta.pivots` | Pivot levels | R | no | A | TR |
| `ta.support_resistance` | Levels from swings | R | no | A | TR |
| `ta.volume_profile` | Volume profile | R | no | A | TR |
| `ta.regime` | Trend, range, volatile label | R | no | A | TR |
| `ta.correlation` | Correlation between symbols | R | no | A | TR |
| `ta.zscore` | Spread z score | R | no | A | TR |
| `ta.volatility` | Realized volatility | R | no | A | TR |
| `ta.patterns` | Candle patterns | R | no | A | TR |
| `ta.features` | Full feature vector for the model | R | no | A | TR |
| `ta.seasonality` | Time of day and weekday stats | R | no | A | TR |
| `ta.custom` | Run a named formula from your strategy YAML | R | no | A | TR |

## 14. strategy and backtest (14)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `strategy.list` | Strategies in YAML | R | no | A | TR |
| `strategy.get` | Rules and params | R | no | A | TR |
| `strategy.signal` | Evaluate one strategy now | R | no | A | TR |
| `strategy.scan` | Run all strategies on all markets | R | no | A | TR |
| `strategy.model_signal` | Ask the trader model for a call | R | no | A | TR |
| `strategy.ensemble` | Combine signals with weights | R | no | A | TR |
| `backtest.run` | Backtest a strategy | WL | no | L C | TR |
| `backtest.walk_forward` | Walk forward test | WL | no | L C | TR |
| `backtest.monte_carlo` | Monte Carlo on trades | WL | no | L C | TR |
| `backtest.report` | Report for a run | R | no | A | TR |
| `backtest.compare` | Compare runs | R | no | A | TR |
| `backtest.best` | Best strategies per market | R | no | A | TR |
| `strategy.param_sweep` | Grid search params | WL | 1st | L C | TR |
| `strategy.save` | Save a new strategy version | WL | 1st | A | TR |

## 15. trade: proposals and paper (16)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `trade.propose_order` | Create a pending order proposal | WL | no | A | TR |
| `trade.propose_exit` | Propose closing a position | WL | no | A | TR |
| `trade.propose_modify` | Propose changing SL or target | WL | no | A | TR |
| `trade.proposals` | Pending proposals | R | no | A | both |
| `trade.risk_check` | Ask the risk engine about a proposal | R | no | C L | TR |
| `trade.paper_fill` | Simulated fill in paper mode | WL | no | A | TR |
| `trade.paper_pnl` | Paper P and L | R | no | A | both |
| `trade.journal_add` | Reason for every action | WL | no | A | TR |
| `trade.journal_search` | Search the journal | R | no | A | both |
| `trade.signal_log` | Signals and later outcomes | R | no | A | both |
| `trade.kill_switch_status` | Is trading halted | R | no | A | both |
| `trade.kill_switch_on` | Halt all trading | S | no | A | both |
| `trade.kill_switch_off` | Resume trading | S | blk | A | none |
| `trade.place_order` | Real order through the gateway | M | blk | C L | none |
| `trade.cancel_order` | Cancel a live order | M | yes | C L | TR |
| `trade.square_off_all` | Emergency exit all | M | yes | C L | TR |

`trade.place_order` is blocked for both agents. Only the gateway places orders after your Discord approval.

## 16. portfolio and accounts (18)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `portfolio.positions` | Open positions | R | no | A | both |
| `portfolio.holdings` | Holdings | R | no | A | both |
| `portfolio.orders` | Today's orders | R | no | A | both |
| `portfolio.trades` | Executed trades | R | no | A | both |
| `portfolio.margins` | Available margin | R | no | A | both |
| `portfolio.pnl_today` | Day P and L | R | no | A | both |
| `portfolio.pnl_month` | Month P and L per market | R | no | A | both |
| `portfolio.exposure` | Exposure by market and side | R | no | A | TR |
| `portfolio.drawdown` | Current drawdown | R | no | A | TR |
| `portfolio.mf` | Mutual funds summary | R | no | A | AR |
| `portfolio.fd_bonds` | FDs and bonds (Wint, Grip, Stable Money records) | R | no | A | AR |
| `portfolio.us` | INDmoney and Alpaca holdings | R | no | A | AR |
| `portfolio.crypto` | Crypto holdings | R | no | A | AR |
| `portfolio.liabilities` | Loans and dues | R | no | A | AR |
| `portfolio.net_worth` | Full summary | R | no | A | AR |
| `portfolio.cashflow` | Upcoming payouts and dues | R | no | A | AR |
| `portfolio.tax_pnl` | Realized gains for tax view | R | no | A | AR |
| `portfolio.eod_report` | End of day report | WL | no | A | both |

## 17. data pipeline (12)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `data.pull_history` | Pull history for a market | WL | no | L C | TR |
| `data.pull_news` | Pull news and geo events | WL | no | L C | TR |
| `data.status` | What data exists and gaps | R | no | A | TR |
| `data.fill_gaps` | Fix missing bars | WL | no | L C | TR |
| `data.export_parquet` | Export a dataset | WL | no | L C | TR |
| `data.sync_hf` | Push logs to private HF dataset | WR | no | A | both |
| `data.sql` | Read only SQL on local DBs | R | no | A | both |
| `data.sheet_read` | Read a Google Sheet | R | no | A | AR |
| `data.sheet_append` | Append rows | WR | 1st | A | AR |
| `data.chart` | Make a PNG chart | WL | no | A | both |
| `data.stats` | Quick stats on a series | R | no | A | both |
| `data.csv_read` | Read CSV | R | no | A | both |

## 18. finetune and models (10)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `ft.dataset_build` | Build SFT set from audit logs | WL | no | L C | AR |
| `ft.dataset_stats` | Size and balance | R | no | A | AR |
| `ft.push_dataset` | Push to HF | WR | 1st | A | AR |
| `ft.colab_notebook` | Write a Colab notebook for a run | WL | no | L | AR |
| `ft.gguf_convert` | Convert and quantize a model | WL | no | L C | AR |
| `ft.download_model` | Download a GGUF to a node | WL | 1st | A | AR |
| `ft.register_alias` | Point an alias to a new GGUF | S | yes | A | AR |
| `ft.eval_run` | Run Code Mode eval on an alias | WL | no | A | AR |
| `ft.eval_compare` | Compare two aliases | R | no | A | AR |
| `ft.rollback_alias` | Go back to the last good model | S | no | A | AR |

## 19. code and git (14)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `git.status` | Repo status | R | no | L | AR |
| `git.log` | Recent commits | R | no | L | AR |
| `git.diff` | Diff | R | no | L | AR |
| `git.pull` | Pull | S | no | L | AR |
| `git.commit` | Commit with a short message | S | 1st | L | AR |
| `git.push` | Push | WR | yes | L | AR |
| `gh.issues` | List issues | R | no | L | AR |
| `gh.pr_list` | List PRs | R | no | L | AR |
| `gh.pr_view` | View a PR | R | no | L | AR |
| `gh.ci_status` | CI checks | R | no | L | AR |
| `code.search` | Search code in a repo | R | no | L | AR |
| `code.run_tests` | Run tests for a project | S | no | L | AR |
| `code.lint` | Lint a project | S | no | L | AR |
| `code.claude_task` | Hand a coding task to Claude Code CLI | S | yes | L | AR |

## 20. hf: Hugging Face (8)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `hf.whoami` | Account check | R | no | A | AR |
| `hf.repo_info` | Model or dataset info | R | no | A | AR |
| `hf.search` | Search models and datasets | R | no | A | AR |
| `hf.downloads` | Download counts for your repos | R | no | A | AR |
| `hf.upload_file` | Upload a file | WR | 1st | A | AR |
| `hf.create_repo` | New repo | WR | yes | A | AR |
| `hf.dataset_rows` | Read dataset rows | R | no | A | AR |
| `hf.space_status` | Space build status | R | no | A | AR |

## 21. jobs: job search support (10)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `jobs.search` | Search boards | R | no | A | AR |
| `jobs.check_link` | Is the posting open | R | no | A | AR |
| `jobs.tracker_read` | Read your tracker sheet | R | no | A | AR |
| `jobs.tracker_update` | Update a row | WR | no | A | AR |
| `jobs.replies_check` | New recruiter replies and bounces | R | no | A | AR |
| `jobs.draft_answer` | Draft a form answer in your voice | R | no | A | AR |
| `jobs.draft_email` | Draft an application email | WR | no | A | AR |
| `jobs.send_email` | Send with the random gap rules | C | yes | A | AR |
| `jobs.digest` | Digest of new openings | C | no | A | AR |
| `jobs.company_brief` | One page on a company | R | no | A | AR |

## 22. docs and reports (10)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `docs.pdf_report` | Make a PDF report | WL | no | L C | both |
| `docs.markdown` | Write a markdown file | WL | no | A | both |
| `docs.daily_brief` | Morning brief | WL | no | A | AR |
| `docs.weekly_review` | Weekly review | WL | no | A | AR |
| `docs.meeting_notes` | Notes from a transcript | WL | no | A | AR |
| `docs.drive_upload` | Upload to Drive | WR | 1st | A | AR |
| `docs.drive_search` | Search Drive | R | no | A | AR |
| `docs.drive_read` | Read a Drive file | R | no | A | AR |
| `docs.notion_page` | Optional Notion page | WR | 1st | A | AR |
| `docs.template_fill` | Fill a document template | WL | no | A | AR |

## 23. finance personal (8)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `fin.expense_add` | Log an expense | WL | no | A | AR |
| `fin.expenses` | Expenses by month and category | R | no | A | AR |
| `fin.bank_alerts` | Parse bank SMS into rows | WL | no | P | AR |
| `fin.bills_due` | Upcoming bills | R | no | A | AR |
| `fin.subscriptions` | Recurring payments | R | no | A | AR |
| `fin.budget_status` | Budget vs actual | R | no | A | AR |
| `fin.invoice_draft` | Draft an invoice | WL | no | A | AR |
| `fin.payment_link` | Create a payment link | M | blk | C | none |

## 24. time, math and text utilities (16)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `time.now` | Time in IST and other zones | R | no | A | both |
| `time.parse` | Natural date to timestamp | R | no | A | both |
| `time.diff` | Difference between times | R | no | A | both |
| `time.market_hours` | Is a market open now | R | no | A | both |
| `math.eval` | Safe arithmetic | R | no | A | both |
| `math.stats` | Mean, std, percentiles | R | no | A | both |
| `math.percent_change` | Percent change | R | no | A | both |
| `math.position_size` | Size from risk and stop | R | no | A | TR |
| `math.compound` | Compound growth | R | no | A | AR |
| `text.regex` | Regex find | R | no | A | both |
| `text.diff` | Text diff | R | no | A | both |
| `text.template` | Fill a template | R | no | A | both |
| `text.truncate_tokens` | Cut text to N tokens | R | no | A | both |
| `text.detect_lang` | Language detection | R | no | A | AR |
| `text.redact` | Remove PII | R | no | A | both |
| `id.uuid` | New id | R | no | A | both |

## 25. vision and audio (10)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `vision.describe` | Describe an image | R | no | L C | AR |
| `vision.ocr` | Text from an image | R | no | A | AR |
| `vision.chart_read` | Read numbers from a chart image | R | no | L C | TR |
| `vision.screen_find` | Find a UI element on a screenshot | R | no | L | AR |
| `audio.tts` | Voice file in Arundhati's voice | WL | no | L | AR |
| `audio.stt` | Speech to text (whisper.cpp) | R | no | A | AR |
| `audio.record` | Record from mic | R | yes | P L | AR |
| `audio.play` | Play audio | WL | no | P L | AR |
| `image.resize` | Resize or compress | WL | no | A | AR |
| `image.qr_read` | Read a QR code | R | no | A | AR |

## 26. android via Shizuku or ADB (10)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `android.foreground_app` | Which app is on screen | R | no | P | AR |
| `android.open_app` | Open an app | S | no | P | AR |
| `android.force_stop` | Stop an app to free RAM | S | 1st | P | AR |
| `android.screenshot` | Phone screenshot | R | 1st | P | AR |
| `android.tap` | Tap at a point | S | yes | P | AR |
| `android.type` | Type text | S | yes | P | AR |
| `android.setting_get` | Read a system setting | R | no | P | AR |
| `android.setting_put` | Change a system setting | S | yes | P | AR |
| `android.child_proc_check` | Is the phantom killer off | R | no | P | AR |
| `android.chrome_cdp_up` | Set up the Chrome CDP forward | S | no | P | AR |

## 27. system and network (10)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `net.ping` | Ping a host | R | no | A | both |
| `net.speed` | Quick speed test | R | no | A | AR |
| `net.tailscale_status` | Tailnet peers | R | no | A | both |
| `net.public_ip` | Current public IP | R | no | A | both |
| `net.dns` | DNS lookup | R | no | A | AR |
| `net.port_check` | Is a port open | R | no | A | AR |
| `sys.uptime` | Uptime of a node | R | no | A | AR |
| `sys.updates` | Pending package updates | R | no | L C | AR |
| `sys.service_status` | Service status on any node | R | no | A | AR |
| `sys.reboot_node` | Reboot cloud node | S | yes | C | AR |

## 28. home and life (8)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `life.maps_eta` | Travel time between places | R | no | A | AR |
| `life.traffic` | Traffic on your usual route | R | no | A | AR |
| `life.fuel_price` | Petrol price in Bengaluru | R | no | A | AR |
| `life.bike_service_due` | Service reminders | R | no | A | AR |
| `life.habit_log` | Log a habit | WL | no | A | AR |
| `life.habit_stats` | Habit streaks | R | no | A | AR |
| `life.shopping_list` | Shopping list | WL | no | A | AR |
| `life.notes` | Quick notes | WL | no | A | AR |

## 29. security and audit (8)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `audit.search` | Search tool call history | R | no | A | AR |
| `audit.today` | What the agents did today | R | no | A | AR |
| `audit.denied` | Denied calls and why | R | no | A | AR |
| `secrets.status` | Which secrets exist (names only) | R | no | A | AR |
| `secrets.rotate` | Rotate a key | S | yes | L | AR |
| `security.login_alerts` | New logins on your accounts | R | no | A | AR |
| `security.tailnet_devices` | Unknown devices on the tailnet | R | no | A | AR |
| `security.lockdown` | Kill switch for all agents | S | no | A | both |

## 30. meta: Code Mode itself (12)

| Tool | Purpose | Side | Approval | Host | Agent |
|---|---|---|---|---|---|
| `meta.tools_search` | Find tools by need (model can ask for more tools) | R | no | A | both |
| `meta.tool_doc` | Full doc for one tool | R | no | A | both |
| `meta.ask_owner` | Ask you a question and wait | C | no | A | both |
| `meta.approve_wait` | Wait for an approval result | R | no | A | both |
| `meta.schedule_script` | Save a script to run on a schedule | WL | 1st | A | AR |
| `meta.saved_scripts` | List saved scripts | R | no | A | AR |
| `meta.run_saved` | Run a saved script | S | no | A | AR |
| `meta.skill_list` | Arundhati skills | R | no | A | AR |
| `meta.skill_run` | Run a skill | S | no | A | AR |
| `meta.delegate_node` | Run a sub task on another node | S | no | A | both |
| `meta.log` | Write a note to the run log | WL | no | A | both |
| `meta.return_file` | Return a file as the result | WL | no | A | both |

## How tools get into a prompt

The model never sees all 403 tools. The selector picks 10 to 25 per request, based on keywords and embeddings. If the model needs more, it calls `meta.tools_search` in its script and the host offers more stubs on the repair turn.
