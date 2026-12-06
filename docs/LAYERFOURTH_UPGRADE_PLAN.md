# layerFourth Upgrade Plan

Current state: Phases 1 to 12 built, 134 tests passing. Phase 13 (soak) and Phase 14 (Chromium fork on a cloud VM) open.
Goal of this plan: take layerFourth from a single user terminal tool to a reliable service that runs on the laptop, the cloud node and the phone, plugs into Arundhati Code Mode, and can be measured.

## 1. Project Definition

### What we add

1. A model backend layer that speaks to any OpenAI compatible server (phone router, `llama-server`, Ollama, cloud APIs) instead of Ollama only.
2. A job system: queue, priorities, retries, checkpoints, resume after crash.
3. A service API so Arundhati, Tradewise and cron jobs can submit jobs.
4. Code Mode tools: layerFourth exposed in `tools.yaml` as `lf.*` tools.
5. Browser layer upgrades: browser pool, profiles, sessions, mobile Chrome CDP mode, proot Chromium mode, headless mode, human like input timing.
6. Extraction upgrades: schema checked structured output, grammar constrained JSON, table and PDF extraction, dedupe, change detection.
7. Memory upgrades: hybrid search, reranking, compaction, source tracking, TTL rules.
8. Safety and politeness: robots rules, rate limits per domain, domain allow and block lists, PII scrubbing, prompt injection guard on page text.
9. Observability: traces, metrics, run reports, screenshots per step.
10. Evaluation: a fixed set of sites and tasks with expected answers, run on every model change.
11. Soak harness to close Phase 13.

### Out of scope

1. The Chromium fork itself (Phase 14 stays a separate cloud VM task).
2. Solving CAPTCHAs. Jobs that hit a CAPTCHA are marked blocked and you get a message.
3. Logging into sites with your personal accounts without a saved profile you created.

## 2. Upgrade list

### U1 Model backend layer

| Item | Detail |
|---|---|
| `llm/backends.py` | One interface: `chat`, `chat_json`, `embed`, `vision`. Backends: `openai_compat`, `ollama`, `anthropic_cli` |
| Role based model config | `planner`, `reasoner`, `rewriter`, `vision`, `embed` each map to a model alias in `models.yaml` |
| JSON grammar mode | Use llama.cpp `json_schema` or GBNF so planner actions are always valid JSON |
| Thinking control | `/no_think` for Qwen3 on action steps, thinking allowed only for the final answer if wanted |
| Token budget per job | Hard cap, job stops cleanly with partial results |
| Fallback chain | Phone, cloud, laptop, in that order, same as the router |

### U2 Job system

| Item | Detail |
|---|---|
| Queue | SQLite queue (single node) or Redis streams (multi node) behind one interface |
| Job states | queued, running, paused, blocked, failed, done, cancelled |
| Priorities | Maps to router priority 3 by default, 4 for bulk crawls |
| Checkpoints | After every page: URL stack, visited set, extracted items, memory ids |
| Resume | On restart, running jobs resume from the last checkpoint |
| Retries | Per step with backoff, per job max attempts |
| Scheduling | Cron like schedules stored in the DB, for watch jobs (price pages, job boards) |
| Cancel and pause | From CLI, API and Discord |

### U3 Service API

| Endpoint | Purpose |
|---|---|
| `POST /jobs` | Submit a job: goal, limits, output schema, priority |
| `GET /jobs/{id}` | Status, progress, partial results |
| `GET /jobs/{id}/events` | Server sent events stream of steps |
| `POST /jobs/{id}/cancel` | Cancel |
| `POST /ask` | Ask a question against core memory only, no browsing |
| `GET /health` | Browser pool, model backends, queue depth |

Auth: shared token plus Tailscale IP allow list.

### U4 Code Mode tools

Exposed in Arundhati `tools.yaml`:

| Tool | Side effect |
|---|---|
| `lf.search(goal, max_pages, schema)` | none |
| `lf.extract(url, schema)` | none |
| `lf.crawl(start_url, rules, max_pages)` | none |
| `lf.watch(url, selector_or_goal, every)` | write_local |
| `lf.ask(question)` | none |
| `lf.job_status(id)` | none |
| `lf.cancel(id)` | write_local |
| `lf.memory_search(query, k)` | none |
| `lf.memory_forget(source)` | write_local |

### U5 Browser layer

| Item | Detail |
|---|---|
| Browser driver interface | One API, three drivers: `desktop_cdp` (current), `proot_cdp` (phone), `android_chrome_cdp` (phone Chrome) |
| Android Chrome driver | Wireless debugging to localhost, `adb forward tcp:9222 localabstract:chrome_devtools_remote`, mobile viewport, touch events instead of mouse |
| Browser pool | N tabs max per node from config (phone 1 to 2, laptop 4 to 6) |
| Profiles | Named Chromium profiles for cookies and logins, encrypted at rest |
| Session persistence | Save and restore cookies and local storage per domain |
| Headless switch | Headed for debug, headless for service mode on cloud |
| Input realism | Bezier mouse paths, typing jitter, scroll pacing (already partly there, make it config driven) |
| Resource blocking | Block ads, fonts and video on low RAM nodes |
| Crash recovery | Detect dead target, reopen tab, restore from checkpoint |
| Screenshot trail | One screenshot per action, stored with the job for debugging |

### U6 Extraction

| Item | Detail |
|---|---|
| Output schema | Every job can carry a JSON Schema. Final answer is validated, repaired once if invalid |
| Table extractor | HTML tables to rows with header detection |
| PDF and file extractor | Download linked PDFs, CSV, XLSX and parse them locally |
| Readability layer | Main content extraction before the DOM stripper to cut tokens |
| Dedupe | Simhash on cleaned text, skip near duplicate pages |
| Change detection | For watch jobs, diff against the last snapshot and report only changes |
| Network sniff upgrade | Detect JSON APIs behind pages and read them directly next time |
| Vision fallback gate | Only when DOM, accessibility tree and network all give less than a minimum text length |
| Language detection | Tag content language, translate only if asked |

### U7 Memory

| Item | Detail |
|---|---|
| Hybrid search | BM25 (SQLite FTS5) plus vectors, merged with reciprocal rank fusion |
| Reranker | Small cross encoder on laptop or cloud. Skipped on phone |
| Source tracking | Every chunk keeps URL, fetch time, job id, extraction layer |
| Freshness | TTL per domain type: news short, docs long |
| Compaction | Nightly job merges near duplicate core memories |
| Shared store option | Use Arundhati's Postgres plus pgvector as the core memory when configured |
| Embedding model swap | Re embed job when the embed model changes, versioned collections |

### U8 Safety and politeness

| Item | Detail |
|---|---|
| robots rules | Respected by default, override per domain in config only by you |
| Rate limits | Per domain token bucket, global concurrency cap |
| Allow and block lists | YAML per node |
| Prompt injection guard | Page text is wrapped as data. A classifier flags text that tries to give instructions. Flagged pages cannot trigger actions like typing into forms |
| Form safety | Typing into forms or clicking submit buttons on non search pages needs approval through Arundhati |
| PII scrub | Strip emails, phone numbers and ids from stored memory unless the job asks to keep them |
| Download limits | Max file size and allowed types |

### U9 Observability

| Item | Detail |
|---|---|
| Structured logs | JSON lines with job id and step id |
| Traces | OpenTelemetry spans per step, exported to a local file or Grafana Tempo on the laptop |
| Metrics | Pages per minute, tokens per page, extraction layer hit rate, vision fallback rate, failure reasons |
| Run report | Markdown report per job with steps, screenshots and sources |
| Discord summary | One line per finished job through Arundhati |

### U10 Evaluation

| Item | Detail |
|---|---|
| Fixed task set | 50 tasks over stable sites (docs pages, Wikipedia, government data pages, a local test site) |
| Local test site | A small static site in the repo with tricky pages: infinite scroll, iframes, shadow DOM, lazy tables, fake popups, injection text |
| Metrics | Answer accuracy, schema validity, pages used, tokens used, time, layer hit rate |
| Gate | Any model or prompt change must not drop accuracy by more than 2 points |
| Per node runs | Same eval on laptop, cloud and phone to compare speed and quality |

### U11 Soak harness (closes Phase 13)

| Item | Detail |
|---|---|
| Runner | Loops the eval set and random watch jobs for 24 to 72 hours |
| Watch | RAM, file handles, Chromium processes, DB size, tokens per hour |
| Fault injection | Kill Chromium, kill the model server, drop network, fill disk to 95 percent |
| Pass rule | No memory growth above 10 percent after warm up, every fault recovered without manual action |

### U12 Packaging

| Item | Detail |
|---|---|
| Config profiles | `laptop.yaml`, `phone.yaml`, `cloud.yaml` |
| Install scripts | Fedora, Termux, proot Debian, Ubuntu ARM |
| Optional Docker image | For the cloud node only |
| CLI | `lf run`, `lf jobs`, `lf ask`, `lf eval`, `lf soak`, `lf serve` |

## 3. Phased Architecture

| Phase | Name | Covers |
|---|---|---|
| L1 | Backend layer | U1 |
| L2 | Job system and service API | U2, U3 |
| L3 | Browser drivers and pool | U5 |
| L4 | Extraction upgrades | U6 |
| L5 | Memory upgrades | U7 |
| L6 | Safety layer | U8 |
| L7 | Observability | U9 |
| L8 | Evaluation and local test site | U10 |
| L9 | Code Mode tools for Arundhati | U4 |
| L10 | Soak harness and Phase 13 close | U11 |
| L11 | Packaging for 3 nodes | U12 |

Order reason: L1 first because every other part calls the model. L8 comes before L9 so tools ship with numbers. Safety (L6) lands before Arundhati can trigger jobs.

## 4. Task Execution Matrix

### L1 Backend layer

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Backend interface and 3 backends | httpx, existing Ollama code | None | Swap model hosts by config |
| Role to alias config | `models.yaml` | Interface | Each stage uses the right model |
| JSON schema output for planner actions | llama.cpp `json_schema` support | Interface | Zero invalid actions |
| Update tests to use a fake backend | Existing test suite | Interface | 134 tests stay green |

### L2 Job system and API

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Queue interface with SQLite impl | SQLite WAL mode | None | Durable jobs |
| Checkpoint format and resume | Job state model | Queue | Crash safe |
| Scheduler for watch jobs | Cron expressions | Queue | Repeating jobs |
| FastAPI service with SSE | FastAPI | Queue | Remote use |
| Auth middleware | Token, IP allow list | Service | Only your nodes |

### L3 Browser drivers

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Driver interface from current CDP code | Refactor only | None | Plug in new drivers |
| Android Chrome driver | ADB over wireless debugging, touch input | Interface | Phone mode B |
| proot Chromium driver | Debian Chromium path and flags | Interface | Phone mode A |
| Pool, profiles, sessions | Config | Interface | Many jobs, logins kept |
| Resource blocking | CDP Fetch domain | Interface | Lower RAM |

### L4 Extraction

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Readability step | Pure Python readability port | None | Fewer tokens |
| Tables, PDFs, files | pdfplumber or pypdf, openpyxl | None | More data types |
| Schema validation and repair | jsonschema | L1 | Valid outputs |
| Simhash dedupe and diffs | Pure Python | None | No repeats, watch diffs |

### L5 Memory

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| FTS5 index next to vectors | SQLite FTS5 | None | Keyword hits |
| Fusion and optional reranker | RRF code, cross encoder on laptop | FTS5 | Better recall |
| Source and TTL fields | Schema migration | None | Fresh answers with sources |
| Postgres plus pgvector adapter | Arundhati DB | None | Shared memory |

### L6 Safety

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| robots and rate limits | urllib robotparser, token buckets | L2 | Polite crawling |
| Injection guard | Rules plus small classifier prompt | L1 | Pages cannot steer the agent |
| Form approval hook | Arundhati approval API | L9 | No surprise submissions |
| PII scrub | Regex set plus allow flag | L5 | Clean memory |

### L7 Observability

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| JSON logs and trace spans | OpenTelemetry SDK | L2 | Debug any step |
| Metrics table and run report | SQLite, Markdown writer | L2 | Numbers per job |

### L8 Evaluation

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Local test site with 20 tricky pages | Static HTML in repo | None | Stable tests |
| 50 task set with answers | YAML | Test site | Repeatable scores |
| `lf eval` command and report | Runner | L1 to L4 | One number per change |

### L9 Code Mode tools

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| `lf.*` entries in `tools.yaml` | Phone node catalog format | L2, L3 | Arundhati can use layerFourth |
| Python client for the service API | httpx | L2 | Bridge calls |
| Job results as compact summaries | Size cap per result | Client | Small model context stays small |

### L10 Soak

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Soak runner and fault injector | psutil, signals | L2 to L8 | Phase 13 closed |
| 72 hour run on laptop, 24 hour run on phone | Real hardware | Runner | Proof it holds |

### L11 Packaging

| Task | Requirement | Depends on | Goal |
|---|---|---|---|
| Node config profiles | YAML | All | One repo, three nodes |
| Install scripts | Bash | All | Fresh install in minutes |
| CLI rework | Typer or argparse | All | One entry point |

## 5. Path to Completion

### How to start

1. Branch `upgrade` in the layerFourth repo.
2. Do L1 first and keep all 134 tests green before anything else.

### How to test each phase

| Phase | Pass when |
|---|---|
| L1 | All old tests pass with the fake backend, a live run works through the phone router |
| L2 | Kill the process mid job, restart, job finishes from its checkpoint |
| L3 | Same task finishes with all three drivers |
| L4 | Schema validity at 100 percent on the eval set, token use per page drops by at least 30 percent |
| L5 | Recall on a memory test set beats the current vector only search |
| L6 | Injection pages in the test site never cause a form action |
| L7 | Every job has a report with screenshots |
| L8 | Baseline scores recorded for current models |
| L9 | Arundhati finishes 10 Code Mode tasks that use `lf.*` |
| L10 | Soak pass rule met |
| L11 | Clean install on phone, laptop and cloud from scripts only |

### How to move between phases

1. Each phase ends with tests added and a short commit.
2. Eval scores are recorded after L4 and after every phase that touches models or prompts.

### How to finish

1. All phases pass.
2. Update `docs/` pages and the README status table.
3. Phase 14 stays tracked as a separate cloud task.
