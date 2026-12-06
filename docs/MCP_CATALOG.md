# MCP Server Catalog

The full candidate list for Arundhati and the trading AI. Mark keep or drop. The MCP adapter turns every kept server into `tools.generated.yaml` entries.

## Read this first

1. **Verify before you install.** This list is from my knowledge up to mid 2026. Repos move, get archived or change names. Check each repo or vendor page before adding it.
2. **Official** means the vendor or the MCP project publishes it. **Community** means a third party. Community servers run with your keys, so read their code first.
3. **Where it runs.** Most servers are Node or Python. Heavy ones run on the laptop or the cloud node and the phone reaches them over Tailscale. `Remote` means the vendor hosts it and you connect with a URL plus OAuth.
4. **Code Mode fit.** High means the tools are read heavy and work well in scripts. Low means it is chatty or has risky write tools.

Columns: Name, Source, Type, What you get, Runs on, Fit, Suggested.

Suggested values: `day1` start with it, `later` useful after the core works, `skip` likely not worth it for you.

Total: 189 servers in 16 groups.

## 1. MCP reference servers (13)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Filesystem | modelcontextprotocol/servers | Official | Read, write, search files in allowed folders | P L C | High | day1 |
| Git | modelcontextprotocol/servers | Official | Status, diff, log, commit on local repos | L | High | day1 |
| Fetch | modelcontextprotocol/servers | Official | Fetch a URL as markdown | A | High | day1 |
| Memory | modelcontextprotocol/servers | Official | Knowledge graph memory | A | Medium | skip (Arundhati has her own) |
| Sequential Thinking | modelcontextprotocol/servers | Official | Step by step thinking tool | A | Low | skip |
| Time | modelcontextprotocol/servers | Official | Time and timezone conversion | A | High | day1 |
| Everything | modelcontextprotocol/servers | Official | Test server with all features | A | Low | later (for adapter tests) |
| SQLite (archived) | `modelcontextprotocol/servers-archived` | Official, archived | SQLite queries | A | High | skip, use a maintained one |
| PostgreSQL (archived) | `modelcontextprotocol/servers-archived` | Official, archived | Read only Postgres | L C | High | skip, use Postgres MCP Pro |
| Puppeteer (archived) | `modelcontextprotocol/servers-archived` | Official, archived | Browser control | L | Low | skip |
| Google Maps (archived) | `modelcontextprotocol/servers-archived` | Official, archived | Geocode, directions | A | Medium | skip |
| Slack (archived) | `modelcontextprotocol/servers-archived` | Official, archived | Slack messages | A | Medium | skip |
| Redis (archived) | `modelcontextprotocol/servers-archived` | Official, archived | Redis commands | A | Medium | skip, use `redis/mcp-redis` |

## 2. Trading, markets and finance data (22)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Kite MCP | Zerodha (mcp.kite.trade) | Official, remote | Portfolio, positions, quotes, orders through your Kite login | Remote | High for reads | day1, reads only, block order tools in policy |
| Alpaca MCP | `alpacahq/alpaca-mcp-server` | Official | US stocks, options, crypto, paper trading | L C | High | day1 for US paper |
| Polygon / Massive MCP | `polygon-io` (now Massive) | Official | US market data, aggregates, news | L C | High | later |
| Alpha Vantage MCP | Alpha Vantage | Official | Stocks, FX, crypto, indicators, fundamentals | A | High | later |
| Financial Datasets MCP | `financial-datasets` | Official | Statements, prices, news for US stocks | A | High | later |
| CoinGecko MCP | CoinGecko | Official, remote | Crypto prices, markets, history | Remote | High | later |
| Twelve Data MCP | Twelve Data | Official | Global prices and indicators | A | High | later |
| Yahoo Finance MCP | Community (several) | Community | Quotes, history, options | A | High | later, verify maintainer |
| Binance MCP | Community | Community | Crypto market data | A | Medium | skip unless you trade there |
| CCXT MCP | Community | Community | Many crypto exchanges, one API | L C | Medium | later |
| SEC EDGAR MCP | Community | Community | Filings for US companies | A | Medium | later |
| FRED MCP | Community | Community | US macro data | A | High | later |
| World Bank data MCP | Community | Community | Global macro data | A | Medium | skip |
| Upstox MCP | Verify | Verify | Indian broker data | A | Medium | verify it exists |
| Groww MCP | Verify | Verify | Portfolio reads | A | Medium | verify it exists |
| Dhan MCP | Verify | Verify | Indian broker data and orders | A | Medium | verify it exists |
| Angel One SmartAPI MCP | Community | Community | Indian broker data | A | Medium | skip |
| Razorpay MCP | `razorpay/razorpay-mcp-server` | Official | Payments, orders, links | A | Low (money) | skip |
| Stripe MCP | Stripe | Official, remote | Payments and billing | Remote | Low (money) | skip |
| PayPal MCP | PayPal | Official, remote | Invoices and payments | Remote | Low (money) | skip |
| TradingView data MCP | Community | Community | Screener and chart data | A | Medium | later, check terms |
| News API MCP | Community | Community | News headlines | A | High | later |

## 3. Web search and research (18)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| SearXNG MCP | Community | Community | Your own private metasearch | L C | High | day1 (self host SearXNG on cloud or laptop) |
| Brave Search MCP | `brave/brave-search-mcp-server` | Official | Web, news, image search, free tier key | A | High | day1 |
| DuckDuckGo MCP | Community | Community | Search without a key | A | High | later |
| Exa MCP | Exa | Official, remote | Neural search, page contents | Remote | High | later |
| Tavily MCP | Tavily | Official | Search plus extract for agents | A | High | later |
| Perplexity MCP | Perplexity | Official | Answer engine calls | A | Medium | skip (paid) |
| Kagi MCP | Kagi | Official | Kagi search and summarizer | A | High | skip (paid) |
| Jina AI MCP | Jina AI | Official, remote | Reader, search, rerank | Remote | High | later |
| Firecrawl MCP | Firecrawl | Official | Scrape and crawl to markdown | A | High | later (overlaps layerFourth) |
| Apify MCP | Apify | Official, remote | Thousands of ready scrapers | Remote | Medium | later |
| Bright Data MCP | Bright Data | Official | Unblocked scraping and SERP | A | Medium | skip (paid) |
| Wikipedia MCP | Community | Community | Article search and summaries | A | High | later |
| arXiv MCP | Community (blazickjp) | Community | Paper search and download | A | High | later |
| Semantic Scholar MCP | Community | Community | Papers and citations | A | High | later |
| PubMed MCP | Community | Community | Medical papers (ClinicalSearch work) | A | High | later |
| YouTube transcript MCP | Community | Community | Video transcripts | A | High | later |
| Hacker News MCP | Community | Community | Stories and comments | A | High | later |
| Reddit MCP | Community | Community | Posts and comments | A | Medium | later |

## 4. Browser and device automation (12)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Playwright MCP | `microsoft/playwright-mcp` | Official | Browser control through accessibility tree | L C | Medium | later (fallback when layerFourth fails) |
| Chrome DevTools MCP | `ChromeDevTools/chrome-devtools-mcp` | Official | Control and debug Chrome over CDP | L | Medium | later |
| Browser Use MCP | `browser-use` | Official | AI browser agent | L C | Low | skip (layerFourth covers it) |
| Browserbase MCP | Browserbase | Official | Cloud browsers | Remote | Medium | skip (paid) |
| Hyperbrowser MCP | Hyperbrowser | Official | Cloud browsers | Remote | Medium | skip |
| `mobile-mcp` | `mobile-next/mobile-mcp` | Community | Control Android and iOS through ADB | L | Medium | later (Arundhati drives your Oppo or the Nothing phone) |
| ADB MCP | Community | Community | Raw ADB commands | L | Medium | later |
| Desktop Commander MCP | `wonderwhy-er/DesktopCommanderMCP` | Community | Terminal, files, processes on a computer | L | Medium | later (overlaps hands agent) |
| Computer control MCP (Linux) | Community | Community | Mouse, keyboard, screenshot | L | Medium | skip (hands agent covers it) |
| Peekaboo or screenshot MCP | Community | Community | Screen capture plus vision | L | Medium | skip |
| AutoHotkey or xdotool MCP | Community | Community | Desktop automation | L | Low | skip |
| Termux MCP | Community | Community | Termux commands as tools | P | Medium | verify, else native tools |

## 5. Code, Git and dev platforms (16)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| GitHub MCP Server | `github/github-mcp-server` | Official, remote or local | Repos, issues, PRs, Actions, code search | Remote L | High | day1 |
| GitLab MCP | GitLab | Official | Projects, issues, MRs | Remote | Medium | skip |
| Context7 | upstash/context7 | Official | Fresh library docs for coding | A | High | later |
| DeepWiki MCP | Cognition | Official, remote | Ask questions about any public repo | Remote | High | later |
| Serena | oraios/serena | Community | Semantic code navigation and edits | L | Medium | later |
| Semgrep MCP | Semgrep | Official | Static analysis | L | High | later |
| Snyk MCP | Snyk CLI | Official | Dependency and code scans | L | Medium | later |
| SonarQube MCP | SonarSource | Official | Code quality issues | L | Medium | skip |
| Socket MCP | Socket | Official, remote | Package supply chain scores | Remote | High | later |
| E2B MCP | E2B | Official | Cloud code sandboxes | Remote | Medium | skip (Code Mode has its own) |
| mcp run python | `pydantic/mcp-run-python` | Official | Python in a Pyodide sandbox through Deno | L C | Medium | later (sandbox reference for Code Mode) |
| Jupyter MCP | `datalayer/jupyter-mcp-server` | Community | Control Jupyter notebooks | L | Medium | later |
| Linear MCP | Linear | Official, remote | Issues and projects | Remote | Medium | skip |
| Atlassian MCP | Atlassian | Official, remote | Jira and Confluence | Remote | Medium | skip (until AWAY needs it) |
| Sentry MCP | getsentry | Official, remote | Errors and issues | Remote | High | later (FuelPilot) |
| Postman MCP | Postman | Official | API collections | Remote | Medium | skip |

## 6. Databases and vector stores (18)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Supabase MCP | `supabase-community/supabase-mcp` | Official | Projects, SQL, migrations | Remote L | High | day1 (read only mode) |
| Postgres MCP Pro | `crystaldba/postgres-mcp` | Community | Postgres queries and tuning | L C | High | day1 (Arundhati DB, read only) |
| Neon MCP | Neon | Official, remote | Neon Postgres | Remote | Medium | skip |
| Prisma MCP | Prisma | Official | Prisma Postgres and migrations | L | Medium | skip |
| MongoDB MCP | `mongodb-js/mongodb-mcp-server` | Official | MongoDB and Atlas | L C | Medium | skip |
| Redis MCP | `redis/mcp-redis` | Official | Redis data | L C | Medium | later (if job queue uses Redis) |
| ClickHouse MCP | ClickHouse | Official | Analytical queries | L C | High | later (tick data at scale) |
| DuckDB / MotherDuck MCP | MotherDuck | Official | DuckDB on local parquet | L C | High | day1 for trading history files |
| SQLite MCP | Community | Community | SQLite queries | A | High | day1 (phone DBs) |
| Elasticsearch MCP | Elastic | Official | Search indices | L C | Medium | skip |
| Qdrant MCP | `qdrant/mcp-server-qdrant` | Official | Vector store and search | L C | High | later |
| Chroma MCP | `chroma-core/chroma-mcp` | Official | Vector store | A | High | later |
| Pinecone MCP | Pinecone | Official | Vector index | Remote | Medium | later (ClinicalSearch uses Pinecone) |
| Milvus MCP | zilliztech | Official | Vector DB | L C | Low | skip |
| Weaviate MCP | Weaviate | Official | Vector DB | L C | Low | skip |
| Neo4j MCP | `neo4j-contrib` | Official | Graph queries and memory | L C | Medium | later (codebase graph project) |
| Google Sheets MCP | Community | Community | Read and write sheets | A | High | later |
| Airtable MCP | Community | Community | Bases and records | A | Medium | skip |

## 7. Cloud, infra and deploy (16)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Cloudflare MCP servers | Cloudflare | Official, remote | Workers, DNS, logs, docs | Remote | Medium | later |
| Vercel MCP | Vercel | Official, remote | Deployments and logs | Remote | Medium | later |
| Netlify MCP | Netlify | Official | Deploys (tradewise docs) | L | Medium | later |
| AWS MCP servers | awslabs/mcp | Official | Many AWS services | L | Low | skip |
| Azure MCP | Microsoft | Official | Azure resources | L | Low | skip |
| gcloud MCP | `googleapis/gcloud-mcp` | Official | Google Cloud CLI tasks | L | Medium | later (GCP bot) |
| Oracle Cloud MCP | Verify | Verify | OCI resources | L | Medium | verify |
| Docker MCP Toolkit and Gateway | Docker | Official | Run MCP servers in containers, one gateway | L C | High | later (good host for many servers on the cloud node) |
| Kubernetes MCP | `containers/kubernetes-mcp-server` | Community | Cluster control | L | Low | skip |
| Terraform MCP | HashiCorp | Official | Registry and workspaces | L | Low | skip |
| Pulumi MCP | Pulumi | Official | Infra as code | L | Low | skip |
| Tailscale MCP | Community | Community | Tailnet devices and ACLs | A | Medium | later |
| Hugging Face MCP | huggingface | Official, remote | Hub search, repos, spaces, jobs | Remote | High | day1 |
| Weights and Biases MCP | wandb | Official | Runs and metrics | A | Medium | later |
| MLflow MCP | MLflow | Official | Traces and runs | L | Medium | skip |
| RunPod MCP | Verify | Verify | Pods for fine tuning | Remote | Medium | verify |

## 8. Observability and analytics (8)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Grafana MCP | `grafana/mcp-grafana` | Official | Dashboards, Prometheus and Loki queries | L C | High | later (node dashboards) |
| Prometheus MCP | Community | Community | PromQL queries | L C | High | later |
| Datadog MCP | Datadog | Official, remote | Metrics and logs | Remote | Low | skip |
| PostHog MCP | PostHog | Official | Product analytics | Remote | Medium | later (FuelPilot) |
| Axiom MCP | Axiom | Official | Log queries | Remote | Low | skip |
| Uptime Kuma MCP | Community | Community | Monitor status | C | High | later |
| Netdata MCP | Netdata | Official | System metrics | L C | Medium | skip (heavy on phone) |
| healthchecks.io MCP | Community | Community | Check status | A | High | later |

## 9. Google and Microsoft productivity (10)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Gmail MCP | Google | Official, remote | Search, read, draft, send | Remote | High | day1 |
| Google Calendar MCP | Google | Official, remote | Events and free time | Remote | High | day1 |
| Google Drive MCP | Google | Official, remote | Files and search | Remote | High | day1 |
| Google Docs and Sheets MCP | Google | Official, remote | Edit docs and sheets | Remote | High | later |
| Google Tasks MCP | Community | Community | Task lists | A | Medium | later |
| Microsoft 365 MCP | Community (softeria) | Community | Outlook, OneDrive, Teams | A | Low | skip |
| Outlook MCP | Community | Community | Mail and calendar | A | Low | skip |
| IMAP and SMTP MCP | Community | Community | Any mailbox | A | Medium | later (Arundhati's own mailbox) |
| Google Maps platform MCP | Verify | Verify | Places and routes | A | Medium | verify |
| Google Keep MCP | Community | Community | Notes | A | Low | skip |

## 10. Messaging and calls (10)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Discord MCP | Community | Community | Read and send in channels | A | High | skip (Arundhati already has Discord natively) |
| Telegram MCP | Community | Community | Bot or user account messages | A | High | later |
| WhatsApp MCP | `lharries/whatsapp-mcp` | Community | Your WhatsApp through the web protocol | L | Medium | later (account ban risk, read the repo notes) |
| Slack MCP | Slack | Official, remote | Channels and messages | Remote | Medium | later (if AWAY uses Slack) |
| Twilio MCP | Twilio | Official, alpha | SMS and calls | A | Medium | skip (paid) |
| ElevenLabs MCP | ElevenLabs | Official | TTS, voices, agents | A | Medium | skip (paid, local TTS instead) |
| Asterisk ARI MCP | Community | Community | Asterisk call control | L | Medium | verify, else native tool |
| Signal MCP | Community | Community | Signal messages | L | Low | skip |
| ntfy MCP | Community | Community | Push notifications | A | High | later |
| Matrix MCP | Community | Community | Matrix rooms | A | Low | skip |

## 11. Notes, tasks and knowledge (10)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Notion MCP | Notion | Official, remote | Pages and databases | Remote | High | later |
| Obsidian MCP | Community | Community | Vault notes | L | High | later |
| Todoist MCP | Doist | Official | Tasks and projects | Remote | High | later |
| Asana MCP | Asana | Official, remote | Tasks | Remote | Low | skip |
| Trello MCP | Community | Community | Boards | A | Low | skip |
| ClickUp MCP | ClickUp | Official | Tasks | Remote | Low | skip |
| Basic Memory MCP | basicmachines | Community | Markdown knowledge base memory | L | Medium | later |
| Mem0 OpenMemory MCP | mem0ai | Official | Shared memory layer | L C | Medium | skip (Arundhati memory) |
| Graphiti MCP | Zep | Official | Temporal knowledge graph memory | L C | Medium | later (research) |
| Readwise MCP | Readwise | Official | Highlights | Remote | Low | skip |

## 12. Documents and files (8)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| MarkItDown MCP | microsoft/markitdown | Official | PDF, Word, Excel, slides to markdown | L C | High | day1 |
| Unstructured MCP | Unstructured | Official | Document parsing pipelines | L C | Medium | later |
| PDF tools MCP | Community | Community | Merge, split, read PDFs | A | High | later |
| Pandoc MCP | Community | Community | Document conversion | L C | Medium | later |
| OCR MCP (Tesseract) | Community | Community | Text from images | L C | High | later |
| Excalidraw MCP | Community | Community | Diagrams | L | Low | skip |
| Mermaid MCP | Community | Community | Diagram rendering | L | Medium | later |
| Figma MCP | Figma | Official, remote | Design files | Remote | Low | skip |

## 13. AI models and media (10)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| Ollama MCP | Community | Community | Call local Ollama models as tools | L | Medium | skip (router covers it) |
| OpenAI compatible LLM MCP | Community | Community | Call any model endpoint | A | Medium | skip |
| Replicate MCP | Replicate | Official | Hosted models | Remote | Low | skip (paid) |
| fal MCP | fal | Official | Image and video models | Remote | Low | skip |
| Whisper MCP | Community | Community | Speech to text | L C | High | later (or native whisper.cpp tool) |
| Piper TTS MCP | Community | Community | Local TTS | L | Medium | later |
| ComfyUI MCP | Community | Community | Image pipelines | L | Low | skip (GTX 1650) |
| Stability AI MCP | Community | Community | Image generation | Remote | Low | skip |
| Kaggle MCP | Community | Community | Datasets and notebooks | A | Medium | later |
| Hugging Face Spaces as tools | huggingface | Official | Call Gradio spaces through the HF MCP | Remote | Medium | later |

## 14. Automation hubs (6)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| n8n MCP | n8n | Official | Expose n8n workflows as tools, call MCP from n8n | C L | High | later (self host on cloud node) |
| Zapier MCP | Zapier | Official, remote | Thousands of app actions | Remote | Medium | skip (paid limits) |
| Make MCP | Make | Official, remote | Scenarios as tools | Remote | Low | skip |
| Pipedream MCP | Pipedream | Official, remote | Many app APIs | Remote | Medium | later |
| Composio MCP | Composio | Official, remote | Many app integrations with auth | Remote | Medium | later |
| Home Assistant MCP | Home Assistant | Official integration | Smart home control | L C | Medium | later (if you add smart plugs, e.g. a fan plug for the phone) |

## 15. Location, weather and life (6)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| OpenStreetMap MCP | Community | Community | Geocoding and places | A | Medium | later |
| OpenWeather MCP | Community | Community | Weather | A | High | later |
| Open Meteo MCP | Community | Community | Free weather, no key | A | High | day1 |
| Spotify MCP | Community | Community | Playback control | L | Low | skip |
| Calendar holidays MCP | Community | Community | Holiday lists | A | Medium | skip (market calendar tool covers it) |
| Flight and travel MCP | Community | Community | Flight search | A | Low | skip |

## 16. Security (6)

| Name | Source | Type | What you get | Runs on | Fit | Suggested |
|---|---|---|---|---|---|---|
| VirusTotal MCP | Community | Community | File and URL reputation | A | Medium | later |
| Shodan MCP | Community | Community | Exposed service lookups | A | Low | skip |
| Have I Been Pwned MCP | Community | Community | Breach checks | A | Medium | later |
| Trivy MCP | Aqua Security | Official | Container and repo scans | L | Medium | later |
| OSV MCP | Community | Community | Vulnerability lookups | A | Medium | later |
| 1Password or Bitwarden MCP | Verify | Verify | Secret access | L | Low | skip (keep secrets out of agents) |

## Day one shortlist

| Server | Why |
|---|---|
| Filesystem, Git, Fetch, Time | Base tools, tiny, safe |
| Kite MCP (reads only) | Portfolio and quotes without writing your own client first |
| Alpaca MCP | US paper trading you already planned |
| SearXNG MCP plus Brave Search MCP | Free search, one private and one hosted |
| GitHub MCP Server | Repos and PRs for Arundhati |
| Supabase MCP and Postgres MCP Pro (read only) | Memory and data |
| DuckDB MCP and SQLite MCP | Trading history files and phone DBs |
| Hugging Face MCP | Datasets, models, your HF pages |
| Gmail, Google Calendar, Google Drive | Secretary work |
| MarkItDown MCP | Any document into text |
| Open Meteo MCP | Weather with no key |

That is 20 servers. Node based ones go on the laptop or the cloud node. Only Fetch, Time, SQLite and Filesystem need to run on the phone itself.
