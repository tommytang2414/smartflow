# SmartFlow — Smart Money Data Pipeline

## Windows paired paper deployment, 2026-12-23 HKT

RES-16-T002. SmartFlowPaperPairs was installed at 01:55 from `23288fbcbde708a55ffca7252396624872acde1b` and updated at 01:58 to `43c6f21f9d19a4913fc339c9973c58d815481452` for the provider's exclusive daily end. See `docs/PAPER_AUTOMATION.md`. The isolated worker and setup launcher are pinned to the second release. Both operator-triggered scheduled runs exited zero. The two daily triggers remain 14:20 and 20:40 HKT with the interactive user and limited privileges. Refresh and Drain stayed enabled. Receipts, task XML and prior action are under `data/research-prototype/performance/releases/<commit>/`. Disable only SmartFlowPaperPairs for rollback. No Mac overlay or delivery change.

Verified 207 tests, 11 existing stock filing covers, eight archived FRST purchases and its live SEC filing as a control only. The worker started in AWAITING_BASIC_SETUP. No raw provider bars or plaintext keys are written by the worker. Historical guidance below describes the original manual enrollment.

At 02:16 HKT the authenticated Basic feed returned eight completed daily bars apiece for SPY, FRST and AAPL through December 21. An isolated historical control reconciled both FRST legs and both timed SPY legs after costs. All 19 targeted tests passed against the installed release. Post-setup manual triggering of the registered task exited zero, receipt 4 verified, AWAITING_SIGNAL with 22 approved reports and 0/30 paired closes. The first clock-triggered run and first prospective pair still need separate observation. Private receipts remain under data/research-prototype/performance/paper/verification.

## Private historical study and prospective paper accounts, 2026-12-23 HKT

Use `docs/SIGNAL_BACKTEST.md` for the offline Windows workflow. The report archive is read directly without opening a live ResearchStore. Private quote observations and historical class checks have no production entitlement. The paper books start from their own enrollment and accept only new, already-resolved approved common-stock signals. Research approval is separate from execution. Never replace a missing observation with a disclosure price. No Mac or Windows production release is part of this work.

## Mac research evidence repair, 2026-12-20 HKT

At 03:52:25 the Mac received overlay `17df7f646a1c1eef611113a3c211756b62678401`
under the existing nonblocking writer lock. Only pack.py, model.py and
followups.py changed in the 29-file release. All file hashes verified after
unlock. Release manifest SHA-256 `58d2a6bc1fef08624b7bc4c39be44d81730f0fd5928145eef54a696faf9f4621`.
The rollback package under `release-history/SEC-11-T007-17df7f6/` contains
`before.zip`, `before.json` and `installed.json`. Verify the archive digest
against the receipt before restoring the three modules and release.json under
the same lock. Preserve newer data and any subsequent releases.

The packet prioritizes new eligible rows within twelve originals per dossier.
The report names both current and new omissions. Follow-up outcomes are
rendered from sealed F records separately from model claims. Approval still
requires independent threads, matching hashes and PASS_WITH_LIMITATIONS.
Six offline tests and both Windows research rehearsals passed. The Mac replay
used the Dec 19 cutoff, recorded source assessments and a read-only subset of
the evidence for the five dossiers. The missing ninth new original returned,
the 18-row case disclosed six omissions, and three follow-up references matched
their originals. The old misattributed output was rejected. No live calls or
manual jobs. The first natural 11:00 cycle and next actual model review are
separate acceptance evidence.

Windows task status 2026-11-05: owner restored only the 10:15 HKT
`SmartFlowResearchRefresh` using windowless Python and data-only mode.
`SmartFlowResearchDrain` remains disabled, including off-host backup retrieval
and queued-mail delivery. See the runbook.

## What This Is

Operational research runbook: `docs/SMARTFLOW_AUTOMATION_RUNBOOK.md`. Windows
retains existing AWS/GWS credentials and bridges sealed inputs/backups/mail to
the authoritative Mac. No auth is copied. Fault episodes are mode-specific;
backup failure/staleness cannot pass by replaying an old archive. Shared model
slot covers actual Codex calls, not data collectors. Private free-price adapter
is unactivated until owner account/key/terms/retention prerequisites are met.

Observed2026-10-18: ordinary Oct15–17 scheduled reports independently passed
after the renderer fix, with pinned pack/report/review hashes. Full off-host
restore1248files/7approved runs/78follow-up attempts passes; recovery and Oct17
status-only weekly mails have exact unique Sent/raw evidence. Owner reviews
remain0 and prices inactive; latest packet resolves only1 of5 names. See
`docs/SMARTFLOW_READINESS_RELEASE.md` for exact receipts and observation cutoff.

Research aliases are now versioned in `config/research-aliases-us.json`, with
adjacent exact SEC proof audit. PCQ Common Shares are a CLOSED_END_FUND and always
context-only; FERG/AMBQ Common Stock and BMBL ClassA have distinct verified keys.
Manual `prepare`/`analyze --security-key` pins an explicit complete target subset;
it does not reset the automated daily reservation or approve old unresolved tasks.

Owner-requested four-target report `R017f8bddd3f02aa3fc15d1a9` passed independent
review on Oct18, with exact class/issuer proof and eight issuer/fund originals.
PCQ is context-only; FERG/AMBQ plan-linked sales and BMBL affiliated forward
arrangements do not establish independent bearish conviction. All prior reports
and the two failed manual attempts remain preserved. Model release `88677de`;
backup-config successor preserves canonical aliases/proofs as well as state.
Prices, NAV/discounts, complete earnings/news and actual owner acceptance remain
separate gaps; this requested report is not a manual acceptance receipt.

Final runtime `be69fba` verified29hashes; model report was generated under
`88677de`. Actual off-host restore1933files/9approved reports/124follow-up attempts
and canonical alias/proof hashes PASS. The automatic daily budget is unchanged;
87questions remain pending. Exact receipts/rollback are in the readiness release.

Readiness work approved 2026-10-13 is tracked in
`docs/SMARTFLOW_READINESS_RELEASE.md`. Research schema v2 executes bounded due
follow-ups without pretending questions are resolved; valid non-directional Form4
gifts may prove exact share class but never become P/S evidence. `cycle` compares
all candidate content and reserves at most one model cycle per HKT day. Its
prepared run is pinned before model calls so interrupted finalization can recover
an already-approved report. Old reports/tasks/evidence remain immutable.

A Python data pipeline for stock-first US/HK smart-money intelligence. The
owner-approved 2026-07-26 direction follows insiders, institutions, Congress
members and Hong Kong disclosed/context sources. Crypto and CoinGlass are
outside active product scope; older crypto inventory below is historical only.

Use `STOCK_FIRST_PRODUCT_SPEC.md` for current product semantics and
`PROJECT_PLAN.md` for release order. The active report remains SEC-only until
each additional stock source passes its v2 gate.

---

## Manual Mac research prototype — 2026-10-08

The owner approved Phase 1 of `docs/SMARTFLOW_MAC_RESEARCH_ARCHITECTURE.md`.
`smartflow.research` is a separate report-only CLI, deployed under
`/Users/vortex/Applications/smartflow-research` with its own Python 3.11 `.venv`.
Use `docs/SMARTFLOW_MAC_RESEARCH_RUNBOOK.md`; keep the existing SEC-only production
reporter, all upstream writers and newsroom services unchanged.

- Download exact S3 versions using existing Windows AWS authentication, transfer
  verified snapshots to Mac, and import into independent research SQLite.
- Explicit in-period single-class SEC-proof aliases; separate unknown classes and
  Form 144 intent. Preserve House ranges, actor dedup and source-specific gates.
- Direct read-only newsroom SQL/original hash verification; support ISO/RFC2822
  source publication dates, unknown availability and research cutoff. Cache chosen
  originals under research state; secondary conclusions/history links are excluded.
- Separate ephemeral GPT analyst/reviewer CLI threads with reduced environment,
  disabled tools/plugins and fail-closed hash/citation/review validation. The current
  CLI's exact Code Mode disabled diagnostic is recorded separately from tool events;
  unknown errors still reject. Approval pins immutable artifacts and research history.
- `prepare` never invokes GPT; `analyze` prepares a new packet and invokes both
  roles; `status` is read-only even while research is running. Mutation locks only
  this research runtime in the originalOct8 baseline. Current operational release
  adds launchd, Windows frozen self-mail/backups and shared model slot; see runbook.
- Bootstrap evidence remains backlog, not false new alerts after first approval;
  track unreviewed evidence separately. Failed runs never advance approved history.

First report `Rab0e08c393cb053cf913389f` passed `PASS_WITH_LIMITATIONS` at
2026-10-08 10:54 HKT: AAPL, AMAT, MSFT, HD, GOOGL; AAPL/AMAT have validated
SEC/House historical joins. SEC current gate holds at Form4 95.07%, Form144 97.02%
14-day reliability; SFC snapshot/report dates are stale. House passes 100% and
zero semantic/orphan/backlog failures. No matching news original for these stocks;
US issuer/earnings/macro coverage is incomplete. Never relax gates to fill reports.

## US research refinement — 2026-10-08

Owner approved direct improvements to the isolated research runtime.
`research.insider` verifies the raw hash and reconstructs production accepted
transaction order before matching Form 4 IDs/signatures. It retains filing owners,
field-specific footnotes, holdings-after and filing-level plan flag without guessing
transaction attribution, current position percentage or motivation. Repetition
counts distinct filings. SEC reliability remains HOLD; no upstream parser fix.

`research.company` reads official keyless SEC submissions and at most two recent
primary company reports per explicit alias on Windows (public contact User-Agent,
serial <=2 requests/sec, stop on 403/429, no redirects). Transfer the immutable bundle
to Mac and pass `--company-context`; loading checks issuer/ticker/accession metadata,
original/extracted text hashes, exact quote offsets and first-observed cutoff.
Each approved run retains its originals in its sealed manifest. This is bounded
company context, not complete earnings exhibits/news/calendar coverage.

Company continuity compares against the manifest-pinned previous PACK.json, using
issuer/accession/raw+text hashes rather than retrieval dates or cited claims alone.
The pack exposes source window start/end/days/interval and deterministic original
change counts; dossier freshness is false when no company document was imported.

The v2 packet/report requires a structured falsifiable thesis with support and
counter citations, invalidation condition and next evidence. Old approved histories
remain immutable. New company context is not a new trade or evidence of an earlier
insider motive. Price/volume/returns are explicitly unavailable until a documented
licensed source and adjustment semantics are approved; do not restore Yahoo helpers.
See `docs/SMARTFLOW_US_RESEARCH_REFINEMENT.md` for audit evidence and source contracts.

Final refined report `R1a0a2aeee56c8bbc9a40ba7e` passed independent review at
2026-10-08 11:54 HKT on isolated release `2668ee6`. Five persistent theses,
nine matched Form 4 rows and eight company originals; GOOGL remains unresolved.
All 43 sealed files, byte-identical report replay and restored state/previous-packet
lookups pass. Consistent off-host backup is
`data/research-prototype/mac-state-backup-us-20261008.zip`; SHA-256
`68858c0a26d7be7e2ddf675f80069456b3239a03253d45a292fb5b6989a0b92e`.
See the runbook for full receipts and hashes. No scheduling, mail or upstream change.

## Project Structure

```
C:\Users\user\SmartFlow\
├── smartflow/
│   ├── config.py              # API keys, DB config, poll intervals
│   ├── db/
│   │   ├── models.py          # SQLAlchemy models (7 tables)
│   │   └── engine.py          # DB connection, init_db()
│   ├── collectors/
│   │   ├── base.py            # BaseCollector abstract class
│   │   ├── sec_insider.py     # SEC Form 4 ✅ DONE
│   │   ├── sec_13f.py         # SEC 13F institutional holdings ✅ DONE
│   │   ├── congress.py        # Congress trades via QuiverQuant ✅ DONE
│   │   ├── sec_form144.py     # Form 144 pre-sale notices ✅ DONE
│   │   ├── sec_13d.py         # SC 13D/13G activist filings ✅ DONE
│   │   ├── crypto_coinglass.py # CoinGlass whale positions ✅ DONE
│   │   ├── hkex_director.py   # HKEX director search ✅
│   ├── hkex_dealings.py   # HKEX director dealings (buy/sell) ✅
│   ├── hkex_ccass.py      # CCASS custody ✅ (RED/AMBER/GREEN signals)
│   ├── hkex_participants.py # CCASS participant list helper ✅
│   ├── hkex_watchlist.py  # CCASS stock watchlist ✅
│   ├── hkex_northbound.py # Stock Connect northbound ✅
│   ├── hkex_short.py      # SFC short position reports ✅
│   ├── finra_darkpool.py  # FINRA ATS dark pool ❌ Blocked
│   ├── crypto_whale.py     # Whale Alert ❌ No free tier
│   ├── crypto_arkham.py   # Arkham Intelligence ❌ No free tier
│   ├── stock_volume.py    # US stock volume anomaly scanner ✅ (Yahoo Finance)
│   ├── stock_regime.py    # Market regime + 52w high/low scanner ✅
│   ├── stock_momentum.py  # Percentile-ranked momentum ✅
│   │   ├── crypto_exchange.py # Glassnode/CoinGlass exchange flows ❌ TODO
│   │   ├── options_tradier.py # Tradier RT options chain ❌ TODO
│   │   └── options_darkpool.py # FINRA + unusual activity ❌ TODO
│   ├── parsers/
│   │   ├── edgar_xml.py       # Form 4 XML parser ✅ (P=BUY, S=SELL only)
│   │   ├── form144_xml.py     # Form 144 XML parser ✅ (CIK→ticker)
│   │   └── hkex_html.py       # HKEX HTML parser ✅
│   ├── scheduler.py           # APScheduler orchestrator ✅ DONE
│   ├── helpers/
│   │   └── yfinance.py       # Yahoo Finance v8 Chart API helper ✅
│   ├── alert_bot.py          # Telegram alert bot ✅ BUILT
│   ├── dashboard.py          # Streamlit dashboard ✅ BUILT
│   └── __main__.py            # CLI entrypoint ✅ DONE
├── data/smartflow.db          # SQLite DB (~1085 signals as of 2026-03-24)
├── logs/smartflow.log
├── presentation-engine.py     # McKinsey PPTX generator
├── smartflow-deck.json        # Deck data
├── .env                       # API keys (never commit)
├── .env.example
└── requirements.txt
```

---

## Database Schema

### `smart_money_signals` — Main table, all signals
```sql
id, source, market, signal_type, ticker, entity_name, entity_type,
direction, quantity, price, value_usd, filed_at, traded_at,
raw_data (JSON), created_at, source_id (UNIQUE — dedup key)
```

- `source`: `sec_form4`, `congress`, `sec_form144`, `coinglass_whale`, etc.
- `market`: `US`, `HK`, `CRYPTO`, `OPTIONS`
- `signal_type`: `insider_buy`, `insider_sell`, `congress_buy`, `13f_holding`, `whale_long`, `whale_short`, etc.
- `direction`: `BUY`, `SELL`, `TRANSFER_IN`, `TRANSFER_OUT`, `HOLD`
- `entity_type`: `insider`, `officer`, `director`, `institution`, `congress`, `whale`

### `tracked_entities` — Watchlist
```sql
id, entity_type, name, identifier (CIK/wallet/HKEX code), market, notes, is_active
```

### `collection_runs` — Audit log
```sql
id, collector, started_at, finished_at, records_found, status, error_message
```

### `CCASSwatchlist`, `CCASSHolding`, `CCASSMetric` — HK CCASS data
```sql
-- CCASSwatchlist: stocks to monitor
id, stock_code (UNIQUE), stock_name, board, notes, is_active, added_at

-- CCASSHolding: daily per-participant holdings
id, stock_code, holding_date, participant_id, participant_name,
participant_type, shares_held, pct_of_total, created_at
UNIQUE(stock_code, holding_date, participant_id)

-- CCASSMetric: daily computed concentration metrics
id, stock_code, metric_date, total_ccass_shares, adjusted_float,
participant_count, broker_count, brkt5, brkt5_prev, brkt5_change,
futu_pct, futu_pct_prev, top1_broker_id, top1_broker_name,
top1_broker_pct, concentration_flag, created_at
UNIQUE(stock_code, metric_date)

### `NorthboundFlow` — Stock Connect daily turnover
```sql
id, trade_date (UNIQUE), northbound_hkd, southbound_hkd,
northbound_quota_pct, created_at
```

### `SFCShortData` — Weekly SFC short position data
```sql
id, week_end_date (UNIQUE), raw_data (JSON), created_at
```

---

## CLI

```bash
# Collect
python -m smartflow collect --source sec_form4
python -m smartflow collect --source coinglass_whale
python -m smartflow collect --source congress
python -m smartflow collect --all

# Query
python -m smartflow query --market US --days 7
python -m smartflow query --ticker AAPL
python -m smartflow query --direction BUY --min-value 500000
python -m smartflow query --source coinglass_whale --limit 50

# Schedule (continuous polling)
python -m smartflow schedule --all
python -m smartflow schedule --source sec_form4,congress,coinglass_whale

# Status
python -m smartflow status
```

---

## Collector Pattern

Every collector inherits `BaseCollector` and implements one method:

```python
class MyCollector(BaseCollector):
    name = "my_source"
    market = "US"

    def fetch(self) -> List[Dict[str, Any]]:
        # Return list of signal dicts with these keys:
        # signal_type, ticker, entity_name, entity_type, direction,
        # quantity, price, value_usd, filed_at, traded_at, raw_data, source_id
        return [...]
```

`BaseCollector.run()` handles: DB session, dedup (via `source_id`), `CollectionRun` logging, error handling.

---

## Environment Variables (`.env`)

```
SEC_EDGAR_EMAIL=tommytang.cc@gmail.com    # Required for EDGAR User-Agent
COINGLASS_API_KEY=replace_me  # Required only when the corrected collector is re-enabled
TG_BOT_TOKEN=                             # Telegram bot token (for alerts)
TG_CHAT_ID=                               # Telegram chat ID (for alerts)
```

Note: Whale Alert has no free tier. Arkham requires credit card. Self-built whale tracker via DEXScreener API (free, no key) — pending VPS test.

---

## Poll Intervals (config.py)

| Collector | Interval | Reason |
|-----------|----------|--------|
| sec_form4 | 5 min | EDGAR Atom feed updates frequently |
| sec_form144 | 60 min | Pre-sale notices, event-driven |
| sec_13d | 60 min | Event-driven, but check hourly |
| sec_13f | 60 min | Quarterly filings |
| congress | 60 min | New disclosures come in batches |
| coinglass_whale | 60 sec | Real-time whale positions (Hyperliquid) |
| coinglass_oi | 60 min | Open interest data (hourly) |
| dex_whale | 5 min | DEX swap feeds (live block number now) |
| whale_alert | 5 min | Whale transfers (0 signals — no free tier) |
| arkham_labels | 60 min | Wallet labels (0 signals — no free tier) |
| hkex_director | 60 min | T+3 filing delay anyway |
| hkex_dealings | 60 min | Director buy/sell (T+3 delay) |
| hkex_ccass | 24h | T+1 daily data |
| hkex_northbound | 5 min | Real-time during HK market hours |
| sfc_short | 24h | Weekly publication (Fridays) |
| nq_si | 24h | NQ short interest composite z-score |
| finra_darkpool | 24h | Weekly publication (BLOCKED) |

---

## Known Issues / Gotchas

- **EDGAR `search-index` does NOT index Form 4 XML** — must use Atom feed (`browse-edgar?output=atom`)
- **SEC requires email in User-Agent** — set `SEC_EDGAR_EMAIL` in `.env` or all EDGAR calls will 403
- **CoinGlass API code field** — response code is string "0" not integer 0 for success
- **SEC company_tickers.json format** — field is `title` (not `name`): `{"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."}`
- **13F source_id dedup** — uses `cusip + filer_cik + date`; CUSIPs can repeat across issuers, watch for collisions
- **FINRA CDN blocked** — Cloudflare blocks non-residential IPs
- **ETF Baskets blocked** — iShares/Vanguard URLs returning 404/403
- **HKEX dealings URL dead** — `www3.hkexnews.hk/more/news/companynews` returns 404. Rewritten using Playwright with `www1.hkexnews.hk/search/titlesearch.xhtml`. Autocomplete click does NOT set hidden `#stockId` field — must set via JS after click.
- **Form 4 direction** — only `P` (purchase) = BUY and `S` (sale) = SELL are true market direction. `M`/`G` = TRANSFER. `F`/`W`/`A`/`D` = HOLD (option exercise/grant/acquired/disposed — not cash market transactions)
- **Whale Alert / Arkham** — no free tier. Self-built solution via DEXScreener API pending.

---

## Current State (2026-04-19)

**VPS running** — PID managed via `~/SmartFlow/smartflow.pid`. Restart via `./smartflow_vps.sh`.

### Scheduler Architecture (as of 2026-04-19)

**Circuit breaker** — after 5 consecutive failures, a collector is backed off to 4h interval.
Log message: `CIRCUIT OPEN — N consecutive failures`. To reset: restart the scheduler.

**Hard timeout** — each collector runs in a ThreadPoolExecutor with a per-collector timeout
(see `COLLECTOR_TIMEOUTS` in `config.py`). Hangs count as failures toward circuit breaker.

**S3 upload** — only when `count > 0` new signals. Not on every run.

**Disabled collectors** (`DISABLED_COLLECTORS` in config.py) — skipped entirely at startup:
| Collector | Reason | Since |
|-----------|--------|-------|
| `dex_whale` | The Graph hosted service shut down (DNS → `error.thegraph.com`) | Jun 2024 |
| `hkex_northbound` | `www3.hkexnews.hk/schin/SC/NorthboundTradingData.aspx` → 404 | Apr 2026 |
| `congress` | QuiverQuant API 401 Unauthorized — free tier revoked | Apr 17, 2026 |
| `nq_si` | Hardcoded Windows path `C:/Users/user/nq-short-interest` — not on VPS | Apr 19, 2026 |
| `whale_alert` | No free tier | Always |
| `arkham_labels` | Requires credit card | Always |

To re-enable a collector once fixed: remove from `DISABLED_COLLECTORS` in `config.py`, commit, pull on VPS, restart via `./smartflow_vps.sh`.

### HKEX www3 Status
- `www3.hkexnews.hk/sdw/search/searchsdw.aspx` (CCASS) — **alive** as of Apr 2026
- `www3.hkexnews.hk/schin/SC/` (Stock Connect) — **dead** (404), hence northbound disabled
- `www3.hkexnews.hk/search/titlesearch.xhtml` → migrated to `www1.hkexnews.hk` (done)

### Known Broken (to fix)
- **Congress trades**: QuiverQuant free tier revoked. Options: (1) pay for QuiverQuant, (2) use House Stock Watcher API (free), (3) scrape disclosure.gov directly.
- **DEX whale**: The Graph deprecated. Options: (1) The Graph Network with API key, (2) use a different free Ethereum data source.
- **HKEX Northbound**: Find new URL on HKEX website for Stock Connect turnover data.

## Current State (2026-04-10)

**VPS running** — `python3 -m smartflow schedule --all` (PID 41116) on `18.139.210.59`. DB: `~/SmartFlow/data/smartflow.db` (3.1MB).

Total signals in DB: **~2950** (as of 2026-04-10).

| Collector | Status | Signals | Notes |
|-----------|--------|---------|-------|
| SEC Form 4 (sec_form4) | ✅ | ~97 | P=BUY, S=SELL only; M/G=TRANSFER |
| Congress trades | ✅ | ~1198 | QuiverQuant free tier |
| SEC Form 144 | ✅ | ~196 | CIK→ticker via SEC company_tickers.json |
| SEC 13F | ✅ | ~387 | Name→ticker via SEC company_tickers.json |
| CoinGlass Whale | ✅ | ~265 | |
| CoinGlass OI | ✅ | ~8 | Open interest |
| HKEX CCASS | ✅ | ~31 | RED/AMBER/GREEN concentration flags |
| HKEX Director | ✅ | ~0 | T+3 delay |
| HKEX Dealings | ✅ | ~27 | Playwright + title search |
| HKEX Northbound | ✅ | ~0 | Real-time Stock Connect |
| SFC Short Position | ✅ | ~0 | Weekly |
| NQ Short Interest | ✅ | ~1 | Rolling z-score (20-period window) |
| DEX Whale (dex_whale) | ✅ FIX | 0→pending | Was static block 19M; now live RPC |
| Whale Alert | ❌ | 0 | No free tier |
| Arkham Labels | ❌ | 0 | No free tier |

Dashboard: `streamlit run smartflow/dashboard.py` → localhost:8501

## Pending APIs / Self-Built Solutions

| Source | Status | Solution |
|--------|--------|----------|
| Whale Alert | ❌ No free tier | Self-built: DEXScreener API (free, no key) |
| Arkham Intelligence | ❌ Credit card required | Self-built: DEXScreener API |
| Glassnode | ❌ Paid $29/mo | Not needed — CoinGlass covers crypto |
| Telegram alerts | Optional | Not critical |

**DEXScreener API** — `https://api.dexscreener.com/latest/dex/tokens/{address}/swaps` — tested 200 OK from Windows. Pending: test from VPS, then rewrite `crypto_dex.py`.

## Design Decisions

1. **SQLite first** — migrate to PostgreSQL only when needed
2. **Collector pattern** — each source = one file, `fetch()` returns list of dicts
3. **`source_id` dedup** — deterministic unique ID per signal
4. **Unified schema** — all markets → one `smart_money_signals` table
5. **APScheduler in-process** — no Celery, no Redis
6. **Rate limit respect** — EDGAR max 10 req/sec
7. **`raw_data` JSON** — store full source record always
8. **S3 upload after each run** — scheduler uploads DB to `s3://smartflow-tommy-db/` after every collector run; Lambda always has fresh data

## VPS Operations

```bash
# Restart scheduler (daily cron does this automatically at 06:00 UTC)
ssh ubuntu@18.139.210.59
cd ~/SmartFlow && ./smartflow_vps.sh

# Check if running
cat smartflow.pid && ps aux | grep $(cat smartflow.pid)

# Tail live log (find today's log file)
tail -f logs/smartflow_$(date +%Y%m%d)_*.log

# Check circuit breaker status
grep 'CIRCUIT OPEN\|Recovered\|Failure [0-9]' logs/smartflow.log | tail -20

# Add/remove disabled collector
# Edit smartflow/config.py → DISABLED_COLLECTORS, commit, pull, restart

# Daily 06:00 UTC runner + dated DB upload result (one JSON block per run)
tail -8 ~/SmartFlow/logs/daily-backup.log
```

The 06:00 crontab line is tracked in `ops/legacy-vps-daily-cron.txt`. It calls
the runner with `/bin/bash` (file mode cannot break it), always attempts the
dated upload to `s3://smartflow-tommy-db/YYYYMMDD/smartflow.db`, and uses
`/usr/local/bin/aws` because cron's PATH has no `/usr/local/bin`. Dated root
prefixes have no lifecycle rule and are kept; `backups/` expires after 30 days.

Previous packets without imported company originals are not a verified empty
baseline; comparison stays NO_COMPARABLE_PREVIOUS_COMPANY_CONTEXT. Missing current
originals are not evidence of removed filings. Changes describe packet coverage,
not a new public filing.

## Changelog

### 2026-11-28 — Legacy VPS daily runner and dated DB backup (audit R29)

- The 06:00 UTC crontab line had failed daily since 2026-07-22 with `Permission denied`: `smartflow_vps.sh` lost its execute bit (mode 664 since 2026-07-21 18:29 UTC; Git tracked it as 100644). The `&&` chain then skipped the dated S3 upload, and the bare `aws` would also have failed because cron's PATH lacks `/usr/local/bin`. No dated DB copy for about four months.
- Owner approved the fix on 2026-11-27. The crontab line now runs `/bin/bash ~/SmartFlow/smartflow_vps.sh`, always attempts the upload with `/usr/local/bin/aws`, and appends a JSON result block (`status` success/failed, both exit codes, object key) to `~/SmartFlow/logs/daily-backup.log`. All other crontab lines are byte-identical. Git now records the script as 100755.
- Before/after crontab: VPS `~/SmartFlow-shadow/backups/AUDIT-R29-20261127T193300Z/`. Rollback: `crontab ~/SmartFlow-shadow/backups/AUDIT-R29-20261127T193300Z/crontab.before`.
- Verified 2026-12-06: eight natural runs (11-28 to 12-05) each logged runner start, a new scheduler PID and `success` with a dated `upload:` receipt. Commit `4bbb574`.

### 2026-11-23 — Backup and input-bundle retention

- The Mac data volume filled on 11-19: every 11:00 run zipped all of `state/` (~2.5 GiB) and every refresh left a bundle on both hosts, with nothing pruning. Daily, weekly, Refresh and Drain then failed. The owner approved removal of the old copies (`C:/Users/User/docs/reviews/2026-11-23-mac-mini-disk-full/MANIFEST.md`).
- `common.prune()` deletes fixed-label entries older than the newest N. Mac keeps 3 backup zips and 3 inbox bundles; Windows keeps 3 refresh entries and 7 backup zips plus all receipts. A failed backup write no longer leaves a partial zip.
- Production Mac overlay `672a180` (code `a7c7831`): `common.py`, `operations.py`, `gateway.py` and `verify_research_readiness.py`, with `release.json` hashes and overlay updated. Before copies and receipts are in `exports/repair-20261123-retention`. Candidate and post-deploy prototype/readiness PASS; no model call. Windows tasks run from the repo checkout. 182 tests PASS.

### 2026-10-25 — Restore read-only newsroom integration

- Production Mac overlay `21232fb` accepts the producer's reader-v3 `reader-status.json` while preserving exact artifact and review verification. Missing/extra/tampered artifacts still fail closed.
- Windows178tests and prototype/readiness checks pass; actual Mac candidate and deployed connector verified16publications with no source DB writes. Code/SQLite backups and deployment receipt are under `exports/repair-20261025`; no model call, research rerun, mail or schedule change.

### 2026-10-08 — US company context and falsifiable research theses

- Added hash/signature-bound Form 4 context and bounded keyless SEC company documents.
- Added thesis/support/counter/invalidation/next-evidence fields and a compact owner view.
- Verified the extended disposable rehearsal and 174 existing regression tests.
- Preserved upstream source gates, production writers and all auth/scheduler/mail boundaries.
- Form 4 derived context v2 exposes weighted-average purchase/sale note wording
  conflicts without rewriting action; report footnotes sort by field for byte replay.


### 2026-10-08 — Manual Mac GPT research prototype

- Mac prototype release commit: `9d1e53f5b68f761b38cdbbbda82aed65eaadb313`;
  final thirteen-file runtime fingerprint comparison passed.
- Added isolated versioned import, explicit identity/evidence adapter, bounded
  five-stock packets, approved history/tasks and independent hash-bound GPT review.
- Deployed the report-only runtime on Mac without modifying collectors, AWS,
  authentication, newsroom scheduler or mail. Successful real roles used distinct
  threads, zero tool items and 135.588 seconds total; no repair required.
- Verified 174 existing tests, compile, nine disposable integration checks on
  Windows/Mac, real artifact hashes and consistent backup/Windows restore.
- Operational limitations and the first approved report are recorded in the runbook
  and handoff; formal scheduling, delivery and source expansion remain separate.

### 2026-09-02 — Non-blocking DevSecOps Observation

- Added a pull-request observation workflow for Gitleaks secret diff, local changed-code Semgrep rules, `pip-audit`, the existing 174-test suite, and `compileall`.
- Third-party Actions and scanner versions are pinned; permissions are read-only; no AWS, VPS, database, email, scheduler, or production secret is available to the workflow.
- Evidence is portable JSON/SARIF with checksums and 30-day artifact retention. The unlocked dependency source is explicitly not treated as production parity.
- Observation remains non-blocking for 14 days with no branch-protection or enforcement change.

### 2026-07-27 — House PTR Parser v4 Production Deployment

- Deployed approved `CONGRESS-HOUSE-PARSER-V4-001` to
  `/home/ubuntu/SmartFlow-shadow` at exact commit `e0d9d47`.
- Created and verified a consistent pre-v4 DB backup with SHA-256
  `1bd34fc96eec38db183e504fd87c5121df725e1d5a73860f71ebdf35eb9f57fc`;
  VPS full/focused suites passed 158/26 tests plus `compileall`.
- No manual collector or reprocessor was run. Scheduled run 29 at
  2026-07-26 20:27:03 UTC created 18 v4 children for DocID `20033725`,
  restored healthy state and left all 18 historical parser errors immutable.
- House audit is release-ready with 296 raw reports, 2,585 events, zero
  raw-only/invalid/FK findings and `quick_check=ok`.
- Published verified S3 version `1OROqnUPMNl0PlRDGgRUMRwtY3LXR1jj`;
  41,009,152 bytes and SHA-256
  `a2fa4ae47f43446c94e90db8e6596ea4ec9043910fea363209b41ff93f5f2795`.
  Four-table/2,911-row restore and byte identity passed.
- The new 14-day House observation ends 2026-08-09 20:27:03 UTC. SEC/SFC,
  Lambda/email, EventBridge, cron, legacy scheduler and firewall state passed
  zero-drift checks. Production deployment commit: `e0d9d47`.

### 2026-07-27 — House PTR Cross-Page Parser v4 Package

- Reproduced DocID `20033725` against the official PDF and confirmed the
  parser was appending an option description's `$20` strike price after the
  already complete `$50,001 - $100,000` disclosed range.
- Added `congress-house-ptr-v4`: amount collection stops at a valid strict
  range, cross-page asset/ticker continuations are retained, and `D:` text is
  stored separately as `transaction_note`.
- Added sanitized cross-page and footer-boundary regression coverage. The
  official PDF now produces 18 events; `TEM` retains bounds `50001`/`100000`,
  null value and the option detail only as a note.
- Local verification passes 158 tests and `compileall`. Production remains on
  v3 and degraded until the separately gated deployment is approved.

### 2026-07-27 — SFC Short Shadow Production Deployment

- Deployed owner-approved `SFC-SHADOW-001 OPTION B @ 2e9ce99` to the isolated
  shadow checkout.
- Built 15 official reports / 18,251 events in a 14,090,240-byte exact-source
  database; manual and daemon cache polls were healthy empty runs.
- Installed the exact daily collector/audit/publisher cron block while retaining
  the complete prior crontab prefix byte-for-byte.
- Added only the approved SFC uploader paths and lifecycle rule. IAM,
  versioning, S3 encryption/hash/restore and all zero-drift gates passed.
- First daemon run started at 2026-07-26 10:42:04 UTC; the 14-day observation
  ends at 2026-08-09 10:42:04 UTC. The existing SEC-only email is unchanged.
- Recorded the pre-existing House raw-only parser failure at DocID `20033725`;
  no House data, parser, schedule or observation history was modified.

### 2026-07-26 — SFC Short Shadow Release Package

- Added strict official-host HTTP acquisition, payload bounds and completed
  weekly-report caching.
- Added verified atomic history publication plus a separate SFC shadow
  runner/audit/snapshot boundary.
- Prepared `SFC_SHORT_SHADOW_RELEASE_RUNBOOK.md` and proposal-only exact S3
  uploader/lifecycle additions; no IAM, lifecycle, cron, Lambda or email change
  was applied.
- Verified 156 tests plus two subtests; the SFC focused suite passed 22 tests.

### 2026-07-26 — House PTR Share-Price Note Remediation

- Production House observation found DocID `20034201` with a disclosed range
  followed by an `@ $price/share ...` note in the same amount column. Three
  fail-closed retries preserved the PDF but left source health degraded.
- Added `congress-house-ptr-v3`, accepting only the observed note grammar,
  preserving the note separately and never changing the disclosed bounds or
  null value. Unknown suffixes remain parser failures.
- Added exact-DocID/hash reprocessing from stored raw PDF evidence without
  rewriting outcomes or health. A production-copy rehearsal inserted nine
  events and zero on rerun; full suite passes 150 tests plus two subtests.
- Deployed exact commit `fd4f16a` after a consistent backup and 150 VPS/24
  focused tests. Production reprocessing inserted nine v3 events and zero on
  rerun while preserving all three historical errors.
- The recovery canary inserted 25 reports/141 events, restored healthy state and
  passed integrity/semantic/evidence audit. Encrypted S3 version
  `7fRjzv45F3Kh2yz2LH6ALHPLa4inAiQl` passed metadata hash and byte-identical
  restore; all SEC/live/AWS controls passed zero drift. Production deployment
  commit: `fd4f16a`.
- Daemon-fired run 12 succeeded at 2026-07-26 03:27:03 UTC with 25 reports/213
  events and 81 reports remaining. The v3 14-day/99% observation runs through
  2026-08-09 03:27:03 UTC.

### 2026-07-26 — House Congress Shadow Production Deployment

- Deployed approved `CONGRESS-HOUSE-SHADOW-001` only to
  `/home/ubuntu/SmartFlow-shadow` at exact commit
  `8235286aaa50d80d93814e0f4e093cb3b85741d3`.
- The first batch and exact cron-wrapper canary produced 50 immutable raw PDFs
  and 274 normalized events across two successful runs. Health is healthy,
  reliability is 100%, and schema/integrity/semantic/evidence audits pass.
- Installed the isolated hourly/daily cron block, exact write-only IAM expansion
  and one Congress lifecycle rule. Published the encrypted 327-row S3 snapshot;
  metadata/download hash and disposable byte-identical restore passed.
- SEC publisher/source health, the legacy DB/PID, live checkout, Lambda,
  EventBridge, email path and ports 22/5001 passed zero-drift checks.
- The first daemon-fired run is due at 2026-07-25 19:27 UTC and starts the
  14-day observation; Congress is not included in email. Production deployment
  commit: `8235286`.

### 2026-07-26 — House Congress Shadow Release Package

- Added cache-aware newest-unseen House acquisition. Completed raw-plus-child
  DocIDs are not redownloaded, raw-only failures remain retryable, empty polls
  are healthy, and each batch is capped at 25 reports/50 MiB/300 seconds.
- Bumped the contract to `congress-house-ptr-v2`. Explicit amendments become
  non-directional reconciliation warnings; cross-page amounts, narrow date
  columns and the open `Spouse/DC Over $1,000,000` range now parse exactly.
- The time-separated 50-report official sample spanning 1 January through
  22 July 2026 produced 556 events, three OCR warnings and zero parser errors.
  A separate official text-layer amendment check remained non-directional.
- Prepared an isolated Congress DB/runtime/scheduler/audit/S3 publisher rather
  than contaminating the SEC-only DB. The dedicated PDF venv is version/hash
  locked and the uploader expansion remains write-only to exact Congress paths.
- Recorded exact production before-state, IAM simulations, retention/cost
  estimate, 14-day gate and evidence-preserving rollback in
  `CONGRESS_HOUSE_SHADOW_RELEASE_RUNBOOK.md`.
- No production resource changed; deployment requires exact-manifest approval.

### 2026-07-26 — Mainland MiniMax M3 Region Fix

- Root cause of the fallback was region mismatch: the owner has a mainland Token Plan, while the implementation and preflight used the separate global platform.
- Pinned production to `api.minimaxi.com/v1/text/chatcompletion_v2` and verified the existing environment secret returns HTTP 200 with exact `MiniMax-M3`.
- Raised the bounded completion from 1,200 to 4,096 tokens so adaptive reasoning can finish, and added strict standalone JSON-fence handling without accepting surrounding commentary.
- M3 prose now omits counts, amounts, percentages, dates and quantities; exact figures remain deterministic after the validator correctly rejected a provider-generated unit conversion/rounding.
- A real production fact-pack passed the complete M3 validator with deterministic `MIXED` / `MANUAL_REVIEW` and three allowlisted evidence IDs. Full suite passes 118 tests.
- Deployed exact commit `52d0b23` with the validated mainland secret stored only in Lambda. Final canary returned `ai_used=true`, sent a 1,216-character M3 brief plus 34,348-byte CSV, wrote the encrypted AI marker and suppressed a duplicate. Pack/privacy/IAM/log/DB/cron/EventBridge/monitoring zero-drift checks passed. Production deployment commit: `52d0b23`.

### 2026-07-25 — M3 Business Owner Brief Design and Implementation

- Added `SMARTFLOW_M3_OWNER_BRIEF_PROPOSAL` in Markdown/DOCX and `SEC_M3_OWNER_BRIEF_RUNBOOK.md` covering business design, architecture, privacy, IAM, cost, risks, deployment and rollback.
- Added a compact deterministic S3 decision pack so Lambda no longer downloads the growing SQLite database; the publisher retains the current consistent DB and creates an append-only monthly archive.
- Added a short owner email with deterministic result/action/top evidence, an all-trusted-row UTF-8 CSV attachment, formula-injection controls and a best-effort sent marker.
- MiniMax-M3 is constrained to prose over a redacted aggregate fact pack. Exact-model/content validation rejects changed facts, unsupported identifiers/numbers/actions, links, thinking traces, trading language and Form 144 execution claims; deterministic fallback remains fully usable.
- Updated IAM desired states so the uploader is write-only to exact current/archive paths and Lambda can read only the decision pack/markers and write only sent markers. Access Analyzer and simulations pass; full suite passes 116 tests, including body-plus-metadata tamper rejection and the no-`ListBucket` missing-marker path.
- No valid API key is installed: historical and current local credentials returned HTTP 401, and accepting provider legal terms is reserved for the account owner.
- Deployed exact commit `f0849f5`. Final canary sent a 1,174-character deterministic-fallback brief plus 37,529-byte CSV, wrote the encrypted marker and suppressed a duplicate. Pack/hash/restore, IAM, logs/privacy, databases, cron, EventBridge, monitoring, legacy runtime and firewall checks passed. Production deployment commit: `f0849f5`.

### 2026-07-25 — SEC Informational Beta Email Package

- Added a deterministic SEC-only email path for the existing `smartflow-report` Lambda. It reads only the isolated v2 beta snapshot, uses no LLM, and emits no directional recommendation.
- Added fail-closed exact-schema, SQLite integrity, source-health/freshness, parser-version, SEC URL and event-semantic validation. Unsafe state sends only a sanitized pause notice.
- Added a consistent shadow snapshot publisher, 23:55 UTC shared-lock cron, exact beta S3 key, scoped uploader/Lambda IAM policies and 30-day non-current beta version retention.
- A real production snapshot dry run included only `sec-form4-v4` and `sec-form144-v1`; 407 superseded v3 events were excluded. Full suite passes 102 tests.
- Deployed owner-approved `SEC-BETA-EMAIL-001` at exact commit `0ece0ff`. The existing 08:00 HKT Lambda returned `informational_beta`, SES accepted the 18,684-character manual message, and CloudWatch showed zero errors/sensitive log content.
- Published and byte-hash verified the 5,701,632-byte v2 snapshot with SSE-S3/versioning; restore verified exactly four tables and 2,256 rows.
- Removed VPS `AmazonS3FullAccess`, activated scoped write-only uploader IAM, switched Lambda to exact beta-object read, removed its unused MiniMax secret, and installed the exact shared-lock 23:55 UTC publisher cron.
- Post-deploy cron/DB/legacy scheduler/EventBridge/monitoring/S3/firewall zero-drift checks passed. Production deployment commit: `0ece0ff`.

### 2026-07-25 — Form 4 v4 Administrative Remediation

- Added official fixtures for accessions `0001461219-26-000003` and `0001461237-26-000005`, both valid transactionless administrative Form 4 filings.
- `sec-form4-v4` accepts only the observed fail-closed shape: Form 4, `notSubjectToSection16=true`, non-empty remarks, and no transaction/holding. It emits one `form4_administrative_notice` with `no_reportable_transaction`, no side, and null quantity/price/value.
- Added `ops/reprocess_sec_form4_raw.py`, requiring an exact accession and matching immutable payload SHA-256. It adds only the missing normalized child and leaves raw evidence, failure history, and source health unchanged.
- Full suite passes 90/90; official fixture agreement is 7/7. A disposable current-production snapshot inserted both children, produced zero insert on rerun, preserved all 14 failure rows, reconciled raw evidence, and passed `quick_check`.
- Deployed exact commit `fcd5e91` under the shared lock after a consistent DB/crontab backup; VPS 90/90 tests and 7/7 fixtures passed before DB mutation.
- Hash-pinned production reprocessing inserted both administrative children and zero on rerun, while preserving all 14 historical failures. Manual and first scheduled runs passed for both sources.
- Post-deploy health, event contract, DB/restore, cron/env/log privacy, and live/AWS zero-drift checks passed. The replacement 14-day window runs through 2026-08-07 18:02:07 UTC. Production deployment commit: `fcd5e91`.

### 2026-07-25 — SEC Shadow Early Go-Live Gate — NO-GO

- The requested final gate ran read-only at 1.718/14 elapsed days. Form 144 passed 41/41; Form 4 passed 481/495 (97.1717%) and was degraded at the snapshot.
- Two valid transactionless Form 4 filings with `notSubjectToSection16=1` and an administrative resignation remark have no transaction/holding. `sec-form4-v3` preserves their raw evidence but rejects them, causing 12 parser failures while they remain in the feed window.
- Direction/proposed semantics, DB integrity, schedule gaps, byte-identical snapshot restores, cron/env/log privacy, and live/AWS zero drift passed.
- Business go-live is blocked. Add a non-directional administrative Form 4 contract, reprocess the immutable evidence, deploy under separate approval, and restart a full 14-day observation without rewriting failure history.

### 2026-07-23 — SEC Shadow Observation Controls

- Added accession caching so unchanged scheduled polls use only the Atom feed rather than repeatedly downloading immutable filing XML.
- Added a 240-second spawned-process boundary around each source; the parent records terminated timeouts into v2 and degrades health.
- Added a strict contact-only scheduled wrapper, shared flock, tracked five-minute/hourly cron block, and daily read-only audit.
- Owner-approved `SEC-OBS-001` was deployed at exact commit `6d9f809` after a verified crontab/SQLite backup; VPS 82/82 tests and both manual wrappers passed.
- Installed the protected contact-only environment, exact five-minute/hourly cron block, and daily audit without touching live SmartFlow or AWS downstream systems.
- First scheduled Form 4 and Form 144 runs completed successfully with no failure kind. The 14-day/99% observation gate runs from 2026-07-23 00:02:05 UTC through 2026-08-06 00:02:05 UTC.
- Post-start audit found both sources healthy at 100% initial reliability, `quick_check=ok`, no contact PII in logs, exact cron isolation, and zero drift in legacy DB/scheduler and AWS controls. Production deployment commit: `6d9f809`.
- Day-1 read-only checkpoint: Form 144 passed 24/24 runs; Form 4 passed 287/288 (99.65%). One correctly classified SEC source failure persisted no partial evidence and recovered at the next interval. Integrity, accession reconciliation, directional/proposed semantics, current health, and zero-drift checks pass.

### 2026-07-23 — SEC-only v2 Shadow Runtime

- Added a production-isolated SEC Form 4/Form 144 shadow runner with strict SEC URL allowlisting, exact-form filtering, accession deduplication, two-request/second throttling, no redirects, bounded responses, and fail-closed contact identity.
- Aggregate source runs now distinguish success/empty from auth/source/parser/schema/persistence failures without allowing later filings to mask an earlier error.
- Live disposable testing exposed valid derivative-only Form 4 filings. Parser contract `sec-form4-v3` preserves derivative fields but assigns no side or directional notional unless the official transaction code is `P` or `S`.
- Official fixtures pass 5/5 (100%); full suite passes 81 tests. Repeated live 2+2 ingestion inserted zero duplicates, and bounded 5+5 ingestion left both sources healthy with `quick_check=ok`.
- `SEC-SHADOW-001` remains v2 DB only: no legacy signals, report, messaging, S3, Lambda, or scheduler output.
- Deployed exact commit `560dc30` to `/home/ubuntu/SmartFlow-shadow`; VPS 81/81 tests passed and the one-shot 5+5 run left both source-health rows healthy.
- Production stored ten immutable raw filings and ten normalized events: four derivative Form 4 events stayed non-directional, one Form 4 sale remained reported, and five Form 144 notices remained proposed.
- Verified the pre-release empty snapshot, post-run DB integrity, no persistent contact environment/cron/process, and zero drift in live SmartFlow/AWS controls. Production deployment commit: `560dc30`.

### 2026-07-23 — Production v2 Shadow Schema

- Deployed exact commit `656b893` to the isolated `/home/ubuntu/SmartFlow-shadow` checkout without changing or restarting `/home/ubuntu/SmartFlow`.
- Created `data/smartflow-v2-shadow.db` with only the four v2 foundation tables and zero rows; WAL, foreign-key validation, `quick_check`, sidecar cleanup, and SHA-256 verification passed.
- VPS full suite passed 69/69 tests. No process runs from the shadow checkout and it has no scheduler, S3, Lambda, or reporting connection.
- Verified zero drift: live PID `640336`, run high-water mark `231829`, signal count `224298`, legacy DB integrity, live S3 metadata, Lambda/EventBridge/alarm state, and public ports `22`/`5001` are unchanged.
- Production deployment commit: `656b893`.

### 2026-07-23 — CoinGlass Owner Deferral Clarified

- Recorded the owner's instruction not to continue CoinGlass work with the third-party paid key.
- Removed CoinGlass from the active next-step handoff; do not use, validate, rotate, or build around that credential.

### 2026-07-23 — CCASS Non-Directional Contract and Compliance Gate

- Official semantics confirm CCASS rows are participant holdings after settlement; HKSCC does not recognise the underlying client beneficial interests.
- Removed directional meaning in the new v2 path: holdings use `custody_snapshot`, concentration uses `concentration_measurement`, and every event has `side=None`.
- Added `attributes` JSON to v2 normalized events for participant type, issued-share percentage, transparent concentration inputs, HHI, and explicit interpretation limits.
- Reconciliation reports custody balance changes only. Missing/new participants are not converted into sales/purchases.
- Local audit: 133,955 holdings, 659 metrics, and 352 unsupported SELL signals. Immutable production snapshot: 316,811 holdings, 1,555 metrics, and 850 unsupported directions (849 SELL, 1 BUY).
- HKEX terms prohibit scripted/mechanical access and systematic database creation without permission. The existing ViewState scraper remains disabled; fixtures are synthetic and no live scrape/history copy was performed.
- Full offline verification covers 66 tests; production remains unchanged.

### 2026-07-23 — SFC Bounded History Rebuild and Publication Freshness

- Audited both `data/smartflow.db` and immutable snapshot `snapshots/2026/07/22/pre-rehabilitation-20260722-013106.db`; each has zero `sfc_short_data` rows.
- Bounded official reconstruction to 2026-04-10, the first Git appearance of `hkex_short.py`, instead of downloading unrelated pre-project history.
- Added `ops/reprocess_sfc_history.py`, which requires a new output path and refuses overwrite, plus read-only `ops/audit_sfc_legacy.py`.
- Disposable live rebuild processed 14 official reports and 17,019 events through v2. The identical rerun observed all 17,019 but inserted zero raw reports or normalized events.
- Added optional event-publication freshness to source health. A successful fetch no longer hides an overdue weekly publication: 2026-07-10 is `stale` on 2026-07-23 with `last_event_exceeded_sla`.
- No production database, schema, scheduler, or collector changed.

### 2026-07-23 — SFC Discovery and Weekly Reconciliation

- Added read-only discovery from the official SFC archive index instead of guessed annual URL patterns.
- Rejects non-SFC links and archive-link/CSV reporting-date mismatches; index drift preserves the HTML evidence and remains a parser failure.
- Added week-over-week reconciliation with explicit `newly_reported` and `not_in_current_report` states; absence is never coerced to zero.
- Live disposable rehearsal discovered 10 July 2026 and normalized all 1,233 rows; the later publication-freshness gate correctly classifies that report as stale on 23 July.
- Full two-week reconciliation compared 1,231 versus 1,233 rows: 761 changed, 470 unchanged, and 2 newly reported.
- Production collectors and schema remain unchanged.

### 2026-07-23 — SFC Weekly Short-Position Contract

- Replaced the legacy semantic assumption in the new v2 path: SFC publishes aggregated reportable net short positions, not weekly short-selling turnover or per-stock short percentages.
- Added strict official CSV parsing for report date, stock code/name, aggregate shares, and aggregate HKD value using exact decimal values.
- Normalized one anonymous `position_snapshot` with `side=SHORT` per stock; no `SELL` action or reporting entity is inferred.
- Parser drift and malformed data preserve the raw CSV, record `failure_kind=parser`, and degrade health; the weekly source uses a ten-day freshness SLA.
- Full offline suite now covers 48 tests. Production collectors and schema remain unchanged.

### 2026-07-23 — SEC Live-Feed Failure Taxonomy

- Added Form 4/Form 144 HTTP ingestion wrappers that require a contact-bearing SEC User-Agent.
- Classified missing identity and HTTP 401/403 as `auth`, request/non-2xx failures as `source`, and malformed successful responses as `parser` with raw-body preservation.
- Verified healthy 200 responses continue through v2 normalization, persistence, outcome, and health refresh.
- Full offline suite now covers 42 tests; the adapter remains disconnected from production collectors.

### 2026-07-23 — Multi-Owner Form 4 Attribution

- Corrected the official Pershing Square fixture to all four reporting owners and all four transactions.
- Form 4 parsing now preserves all owners and role flags; normalization stores them in `entities` under one deterministic group entity per filing transaction.
- Avoided multiplying the same transaction across owners, which would overstate shares and value.
- Fixed unreachable date parsing that had left Form 4 normalized `event_at` empty; timestamps now normalize to UTC.
- Bumped Form 4 parser version to `sec-form4-v2`; official fixture agreement remains 100%.

### 2026-07-23 — SQLite Snapshot and Restore Rehearsal

- Added SQLite backup/restore helpers and a CLI verifier for local databases or S3 snapshot objects.
- Restore targets are never overwritten; verification compares schema, row counts, `quick_check`, and SHA-256 bytes.
- Local legacy rehearsal passed for 78,663,680 bytes, 8 tables, and 319,825 rows.
- Dated production snapshot rehearsal passed for 201,900,032 bytes, 8 tables, and 774,475 rows; snapshot and restored SHA-256 values matched.
- S3 remained read-only and generated local temporary files were cleaned automatically.

### 2026-07-23 — Parent-Observed Timeout Outcomes

- Extracted structured outcome and health refresh logic for reuse by ingestion and runtime code.
- Added a v2 process adapter that records timeout evidence from the surviving parent after the child is terminated and joined.
- Verified a 10-second child is terminated at 0.2 seconds and recorded as timeout/degraded; production wiring remains intentionally disabled.

### 2026-07-23 — Official SEC Fixture Agreement Gate

- Expanded official-source coverage with actual Shift4 P-purchase and Coca-Cola S-sale Form 4 filings.
- Added a machine-readable fixture manifest and verifier with a 95% release threshold.
- Verified all four maintained official fixtures at 100% agreement; no production collector was enabled.

### 2026-07-22 — Offline SEC Ingestion Gate

- Wired an offline Form 4/Form 144 ingestion service through raw XML capture, parser, transaction normalizer, atomic persistence, structured run outcome, and source-health refresh.
- Successful reruns retain observed event counts while inserting zero duplicates.
- Malformed XML preserves the raw filing and records `failure_kind=parser`; normalizer contract failures preserve raw evidence and record `failure_kind=schema`.
- Added end-to-end tests for Form 4, Form 144, idempotent reruns, parser failure, schema failure, and health transitions.
- Full offline suite passes 33 tests; legacy-copy migration rehearsal remains repeatable with `quick_check=ok`.
- The service remains disconnected from production collectors; no collector, production schema, or report was enabled.

### 2026-07-22 — Source Health and Freshness Semantics

- Added the v2 `source_health` current-state table with explicit healthy, stale, degraded, unknown, and disabled states.
- Added source-specific cadence/SLA policies and deterministic evaluation from the latest run plus last successful collection timestamp.
- A recent successful empty result is healthy; auth/schema/parser/source/timeout failures remain degraded and cannot masquerade as no events.
- Added idempotent current-health persistence and tests for empty, timeout, stale, disabled, unknown, and state-update behavior.
- Full offline suite passes 29 tests; the repeatable migration rehearsal now verifies four v2 tables without changing 8 legacy tables or 319,825 rows.

### 2026-07-22 — Transaction-Level SEC Evidence Pipeline

- Added atomic, idempotent v2 persistence for one immutable raw filing and all derived normalized events.
- Rejects changed payloads and normalized identities attached to different raw evidence instead of overwriting or silently deduplicating them.
- Added transaction-level Form 4 normalization with distinct action and side; only P/S events receive BUY/SELL sides and every event links to its filing evidence.
- Added Form 144 normalization as `proposed_sale` with `side=SELL` and `execution_status=proposed`, keeping sale intent distinct from execution.
- Preserved exact decimal inputs and normalized SEC timestamps to UTC.
- Expanded the full offline suite to 24 passing tests and repeated the legacy-copy migration rehearsal successfully.
- Kept v2 persistence and normalizers disconnected from production collectors pending individual release gates.

### 2026-07-22 — Enforceable Collector Timeouts

- Replaced the scheduler's `ThreadPoolExecutor` timeout with a cross-platform spawned-process boundary.
- A timed-out collector is now terminated and joined before the scheduler continues, so a hung worker cannot linger behind a false hard-timeout log.
- Preserved circuit-breaker and conditional S3-upload behavior in the parent scheduler process.
- Added tests for child return values, remote failures, and actual wall-clock termination; the full offline suite now passes 17 tests.
- Kept the runtime change undeployed and all collectors disabled pending v2 persistence and source release gates.

### 2026-07-22 — V2 Evidence Schema Foundation

- Added isolated `raw_events`, `normalized_events_v2`, and `collector_runs_v2` models without changing legacy `Base` or `init_db()`.
- Added deterministic source-event IDs, canonical payload hashing, source/raw evidence links, parser versions, quality state, structured failure taxonomy, and fixed-precision numeric fields.
- Added explicit repeatable schema creation and a disposable-copy migration verifier.
- Applied the schema twice to the local 78.7 MB legacy DB backup: 8 legacy tables and 319,825 rows were unchanged, all three v2 tables were present, and `PRAGMA quick_check` returned `ok`.
- Expanded the offline suite to 14 passing tests, including uniqueness, precision, migration repeatability, legacy compatibility, and empty-vs-failure semantics.

### 2026-07-22 — SEC Parser Correctness Foundation

- Added deterministic SEC Form 4 and Form 144 fixtures plus focused `unittest` parser contracts.
- Fixed Form 4 aggregation so non-market codes cannot default to `SELL` or inflate directional notional; mixed P/S filings now remain `MIXED`.
- Preserved acquired/disposed codes and accepted official boolean relationship values such as `true`.
- Fixed the SEC `company_tickers.json` `cik_str` mapping and Form 144 relationship extraction.
- Reclassified Form 144 output as proposed-sale intent with no executed `traded_at`, and changed filing identities to accession-based source IDs.
- Kept all production collectors disabled; this change is a tested Phase 1 foundation, not a production re-enable.

### 2026-07-22 — Lightsail Ingress Audit

- Mapped every public Lightsail rule to the actual shared-host service before proposing closure; no production firewall rule was changed.
- Identified `5001` as the active CCSP Quiz API, `8080` as an unauthenticated Watchtower dashboard, and `8501` as stale with no listener.
- Confirmed UFW is inactive, SSH still permits direct root key login, IMDSv1 is enabled, Tailscale is absent, and the running SSM Agent is not registered as an alternate admin path.
- Corrected the local Lightsail private-key ACL after explicit approval by removing broad inherited access and retaining only the owner, `SYSTEM`, and `Administrators`; CLI SSH verification passed.
- Removed only public `8080` and `8501`, leaving `22` and the active CCSP `5001` rule unchanged; tracked desired and rollback states under `ops/`.
- Verified Watchtower remains healthy on localhost, external Watchtower access is blocked, CCSP still returns its expected unauthenticated 401, and SmartFlow PID plus database counters are unchanged.
- Production deployment commit: `d8e1aed`.

### 2026-07-22 — Lambda Failure Monitoring

- Repaired the existing `smartflow-report-errors` alarm by setting missing data to `notBreaching` while preserving its one-error threshold and SNS actions.
- Set `/aws/lambda/smartflow-report` retention to 30 days.
- Added and confirmed `TOMMYTANG2414@GMAIL.COM` on `smartflow-lambda-alerts`; SNS accepted the labelled test message as `1eba8770-9eb6-5471-b866-e5a95bb1a13b`, and the recipient confirmed delivery.
- Left the enabled daily EventBridge schedule, default retry behaviour, and absent DLQ unchanged for separate review.

### 2026-07-22 — Lambda Least-Privilege IAM

- Replaced `AmazonS3ReadOnlyAccess`, `AmazonSESFullAccess`, and `CloudWatchLogsFullAccess` on `smartflow-lambda-role` with tracked inline policy `SmartFlowLambdaRuntime` from commit `846c6dd`.
- Restricted S3 to the live `smartflow.db`, SES to the exact sender/recipient route, and CloudWatch Logs to `/aws/lambda/smartflow-report`.
- Initial SES verification failed because sandbox authorization also evaluated the recipient identity; rollback reattached all three policies, then the corrected condition-scoped policy was deployed.
- Final containment invoke returned HTTP 200, sent the remediation email, wrote scoped logs, and skipped the DB and MiniMax path. The role now has zero attached managed policies.

### 2026-07-22 — S3 Versioning and Scoped Retention

- Enabled versioning on `smartflow-tommy-db` and replaced the blanket 30-day expiry with the reviewed lifecycle in `ops/s3-lifecycle.json`.
- Retained `snapshots/` indefinitely, kept live DB non-current versions for 30 days, and retained operational backups plus `short-alpha/` objects for 30 days.
- Changed VPS restart backups to `backups/YYYYMMDD/smartflow.db`; deployed commit `d9ba3fb` without restarting scheduler PID `640336`.
- Verified the live lifecycle against the tracked desired state and confirmed the Phase 0 snapshot and current DB remained visible and encrypted.
- Deferred CoinGlass provider revocation because the paid credential belongs to a third party; SmartFlow files and runtimes remain cleared.

### 2026-07-22 — Rehabilitation Programme Approved

- Added `PROJECT_PLAN.md` covering the correctness-first business, functional, technical, security, reporting, and signal-validation roadmap.
- Froze new-source expansion until the programme release gates pass.
- Established that the legacy production database remains immutable and that Phase 0 must disable authoritative `LONG`/`SHORT` reporting or mark it explicitly unverified during remediation.
- Defined a 2026-09-06 decision gate for retaining SmartFlow as directional intelligence or a descriptive research platform.
- Started Phase 0 and recorded the production before-state in `PHASE0_RUNBOOK.md`.
- Preserved and verified the pre-rehabilitation production DB at `s3://smartflow-tommy-db/snapshots/2026/07/22/pre-rehabilitation-20260722-013106.db`; SQLite `PRAGMA quick_check` returned `ok`.
- Added and locally verified Lambda `REPORT_MODE=containment`; it sends a remediation notice without downloading the DB, querying legacy signals, or calling MiniMax.
- Deployed containment mode to the production Lambda from rewritten commit `a26a22f`; manual invocation returned `status=containment`, sent the remediation notice, and confirmed no DB download or MiniMax call. Pre-change Lambda is preserved as version `1`.
- Added the P0-003 collector containment policy: all 19 legacy collectors are disabled until their source-specific release gates pass, with guards in scheduler and manual CLI paths.
- Deployed P0-003 to the VPS from rewritten commit `b8d9841`; all 19 collectors were skipped, one scheduler process remained healthy, and the collection-run high-water mark stayed at `231829` beyond the former 60-second interval.
- Redacted the exposed CoinGlass credential from current tracked documentation and cleared it from local/VPS runtime environments. Provider revocation remains pending authenticated CoinGlass access; do not create a replacement until the v2 collector is release-ready.
- Rewrote all 24 Git commits with `git-filter-repo` after explicit approval and force-pushed with a lease; fresh-clone and VPS all-ref scans found zero credential hits. The VPS-only stash was sanitized and preserved as `refs/archive/sanitized-vps-stash`.

### 2026-05-24 — US Stock Market Flow Enhancement (Phase 1 & 2)

**3 new collectors added:**
- `stock_volume.py` — volume anomaly scanner (volume > 3x 20d avg). Source: Yahoo Finance v8 Chart API.
- `stock_regime.py` — SPY/VIX composite (BULL/NEUTRAL/RISK_OFF) + 52w high/low per stock.
- `stock_momentum.py` — percentile-ranked momentum across 1d/5d/20d/60d timeframes.

**Infrastructure:**
- `helpers/yfinance.py` — shared Yahoo Finance v8 Chart API helper. No key required.
- `data/stock_universe.toml` — ticker universe config (38 stocks/ETFs), editable without code changes.

**Poll intervals:** stock_volume 15min, stock_regime 15min, stock_momentum hourly.

**Deprecation notices added** to crypto_whale.py, crypto_arkham.py, hkex_northbound.py docstrings.

Commit `f6c7a59` after the credential-history rewrite.

- Removed `SmartFlow.lnk` from Windows Startup folder (`AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup`)
- SmartFlow now runs exclusively on VPS (`18.139.210.59`), no local autostart needed

### 2026-04-19 — Circuit Breaker + Dead Collector Cleanup + VPS Restart Fix

**Root cause investigation** — found 6 problems that had accumulated since Apr 10:
1. `smartflow_vps.sh` — no execute permission (cron silently failed for 9 days)
2. `dex_whale` — The Graph hosted service dead, 1440 DNS error lines/day
3. `hkex_northbound` — `www3.hkexnews.hk/schin` 404, 288 errors/day
4. `hkex_ccass` + `hkex_dealings` — hanging silently; `as_completed()` had no timeout;
   APScheduler `max_instances=1` caused starvation (no new signals for 7 days)
5. Congress API — QuiverQuant 401 since Apr 17 (free tier revoked)
6. S3 upload on every run including 0-signal runs (~2880 unnecessary PUTs/day)

**Fixes:**
- `smartflow_vps.sh` rewritten: PID file management, stray process cleanup, startup verification, pre-restart S3 backup
- `config.py`: added `DISABLED_COLLECTORS`, `CIRCUIT_BREAKER_THRESHOLD/BACKOFF`, `COLLECTOR_TIMEOUTS`
- `scheduler.py` rewritten: circuit breaker (5 fails → 4h backoff), hard timeout per collector (ThreadPoolExecutor + `future.result(timeout)`), S3 only on `count > 0`, disabled collector skip
- `hkex_ccass.py`: `as_completed(timeout=800s)` prevents infinite hang
- `hkex_dealings.py`: `page.set_default_timeout(15000)` + explicit timeouts on locator actions
- Commit `1ff8169` after the credential-history rewrite; deployed to VPS with scheduler PID=380964

### 2026-04-10 — Bug Fixes + VPS + Whale Tracker Rebuild

**6 critical bug fixes:**

1. **crypto_dex.py** — `get_recent_block_number()` returned static `19000000` (Sep 2023). Replaced with live ETH block number via `https://eth.public-rpc.com`. Falls back to static only if RPC fails.

2. **edgar_xml.py (Form 4)** — Transaction code `A` (Acquired) and `D` (Disposed) were being mapped to BUY/SELL. These represent stock option exercises, gifts, etc. — not true market direction. Fixed: only `P`=BUY, `S`=SELL are true direction. `M`/`G`=TRANSFER. `F`/`W`/`A`/`D`=HOLD.

3. **form144_xml.py** — Form 144 ticker was `None` for all signals. Added CIK→ticker lookup via SEC `company_tickers.json` (cached at startup). `issuer_cik` → SEC ticker.

4. **sec_13f.py** — 13F holdings returned company name instead of ticker (e.g. "MICROSOFT CORP" instead of "MSFT"). Major rewrite: added 18K+ entry name→ticker cache using SEC `company_tickers.json`. Normalizes names (strips punctuation, common suffixes: INC/CORP/CO/LTD/LLC/HOLDINGS/GROUP/PARTNERS/LP/GP/etc.). Tested: WALMART IN→WMT ✅, MICROSOFT CORP→MSFT ✅, VISA INC→V ✅.

5. **nq_si.py** — `expanding()` z-score was statistically meaningless (early period had tiny sample size). Changed to `rolling(window=20, min_periods=20)`.

6. **hkex_ccass.py** — Same stock could fire both RED (SELL) and accumulation spike (BUY) simultaneously. Fixed: RED flag now blocks simultaneous accumulation signal. RED takes priority.

**S3 upload in scheduler** — `scheduler.py` now uploads `smartflow.db` to `s3://smartflow-tommy-db/smartflow.db` after each collector run. Lambda always has fresh data.

**VPS state (confirmed via SSH 2026-04-10):**
- Process: `python3 -m smartflow schedule --all` (PID 41116)
- SmartFlow code: `~/SmartFlow/` (git clone from GitHub, not the old no-git directory)
- boto3 installed: `pip install -q boto3`
- DB: `~/SmartFlow/data/smartflow.db` (3.1MB, ~2950 signals)

**Whale tracker self-built** — Whale Alert has no free tier. Arkham requires credit card. Building own whale tracker via DEXScreener API (free, no key, tested 200 OK). Pending: test from VPS, then rewrite `crypto_dex.py`.

### 2026-04-10 — Lambda Daily Report Pipeline LIVE

**AWS Lambda pipeline deployed** — fully automated daily research report:

- Lambda function `smartflow-report` deployed (Python 3.12, 90s timeout)
- S3 bucket `smartflow-tommy-db` for DB storage
- EventBridge rule `smartflow-daily-report` triggers daily at 08:00 HK time
- MiniMax-M2.7 generates Chinese research report from SmartFlow data
- SES sends report to TOMMYTANG2414@GMAIL.COM
- All Lambda code in `lambda/` directory, deployed via zip package

**Fixes along the way:**
- DB_PATH env var stuck on Windows path — fixed via --cli-input-json
- cp950 encoding crash in Lambda runtime — fixed by replacing logging with stdout.buffer binary writes
- MiniMax-Text-01 not supported — changed to MiniMax-M2.7
- SES email not verified — verified both sender/receiver in SES sandbox
- MiniMax API timeout (30s) — increased to 60s, Lambda timeout to 90s

### 2026-04-10 — Phase 2 Complete, VPS Deployment

**HKEX Dealings rewrite** — `www3.hkexnews.hk/more/news/companynews` returned 404. Completely rewritten using Playwright + `www1.hkexnews.hk/search/titlesearch.xhtml`. Key fix: autocomplete click does NOT set hidden `#stockId` field — must set via JS after click. Parses 4-cell results table (Release Time, Stock Code, Stock Short Name, Document). Tracks director dealings (17350 = 0 results → falls back to "Change in Directors" 12350) and director changes.

**VPS deployment** — SmartFlow moved to AWS Lightsail (`18.139.210.59`). Data collection now runs on cloud:
- SmartFlow code at `~/SmartFlow/`
- Cron job: `0 6 * * * ~/SmartFlow/smartflow_vps.sh` (daily 06:00 UTC)
- Log rotation: `0 7 * * * ~/SmartFlow/cleanup_logs.sh` (keep 7 days)
- DB stays on VPS at `~/SmartFlow/data/smartflow.db`
- Stale `hkex_dealings` running status fixed in DB

**SSH access** — use user `ubuntu`. The historical `PycharmProjects\CryptoStrategy` key path is stale as of 2026-07-23; resolve an existing `LightsailDefaultKey-ap-southeast-1.pem` at runtime and validate it before SSH. Do not copy, move, or loosen the protected key ACL as part of a SmartFlow deploy.

**Windows scheduler removed** — `SmartFlow_Scheduler` Windows Task Scheduler task deleted. All collection now on VPS.

**GitHub backup** — repo created at `https://github.com/tommytang2414/smartflow`. Initial commit: Phase 1-2 code (44 files). README.md added. `.env` excluded via `.gitignore`.

**README** — full project documentation written: quick start, CLI reference, collector pattern, DB schema, VPS ops, design decisions.

## Lambda Daily Report Pipeline

Fully automated daily research report generation using AWS Lambda + MiniMax + SES.

### Architecture

```
VPS @ 06:00 HK time
    → Collectors run → smartflow.db updated
    → aws s3 cp smartflow.db s3://smartflow-tommy-db/smartflow.db

AWS Lambda @ 08:00 HK time (EventBridge cron)
    → Download smartflow.db from S3
    → Run queries.py → daily_brief() JSON
    → Build Chinese prompt → MiniMax-M2.7
    → Send report via SES to TOMMYTANG2414@GMAIL.COM
```

### Lambda Function: smartflow-report

| Setting | Value |
|---------|-------|
| Runtime | Python 3.12 |
| Timeout | 90 seconds |
| Memory | 512 MB |
| Handler | lambda_function.handler |
| S3 Bucket | smartflow-tommy-db |
| Key | smartflow.db |
| Model | MiniMax-M2.7 |
| Email | SES → TOMMYTANG2414@GMAIL.COM |

### AWS Resources

| Resource | ARN / ID |
|----------|----------|
| S3 Bucket | smartflow-tommy-db |
| Lambda | smartflow-report (ap-southeast-1:760981412816) |
| IAM Role | smartflow-lambda-role |
| SES From | tommytang.cc@gmail.com |
| SES To | TOMMYTANG2414@GMAIL.COM |
| EventBridge | smartflow-daily-report (cron: 0 0 * * ? * = 08:00 HK) |

### Lambda Env Vars

```
S3_BUCKET=smartflow-tommy-db
DB_PATH=/tmp/smartflow.db
SES_FROM=tommytang.cc@gmail.com
EMAIL_TO=TOMMYTANG2414@GMAIL.COM
MINIMAX_API_KEY=sk-cp-...
PYTHONIOENCODING=utf-8
```

### Deploy Lambda

Routine code updates use `py -3 -B ops/deploy_lambda.py --mode package` first (offline).
The exact package contains `lambda_function.py`, `beta_report.py`, and `owner_brief.py`.
Legacy `queries.py` is excluded. See `ops/AWS_ROUTINE_RELEASE.md`.

`--mode check` contacts AWS with the existing default profile and performs a permission dry-run.
`--mode apply` requires the reviewed package SHA-256 and a fresh ignored backup directory.
It does not change IAM, environment, role, schedules, URLs or invoke the handler.

### Application verification

Observe the next normal scheduled execution and check sanitized logs/output.
A manual Lambda invocation can send email and write state; it is not a side-effect-free smoke test.
Owner-only bootstrap/security changes remain separate from the routine entrypoint.

### View Logs

```powershell
aws logs get-log-events --log-group-name /aws/lambda/smartflow-report --log-stream-name (Get newest)
```

### MiniMax Model

Model: `MiniMax-M2.7` — only model supported by this API key plan.

### SES Status

Both tommytang.cc@gmail.com and TOMMYTANG2414@GMAIL.COM are verified in SES sandbox.

To send to any email: AWS Console → SES → Account → Request Production Access.

## Export

```bash
# Export all data to CSV
python -c "
import csv
from smartflow.db.engine import get_session, init_db
from smartflow.db.models import SmartMoneySignal
init_db()
session = get_session()
signals = session.query(SmartMoneySignal).all()
with open('smartflow_all_data.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['Date','Source','Signal Type','Ticker','Entity','Direction','Value (USD)','Traded At'])
    for s in signals:
        writer.writerow([s.created_at,s.source,s.signal_type,s.ticker,s.entity_name,s.direction,s.value_usd,s.traded_at])
session.close()
"
```
