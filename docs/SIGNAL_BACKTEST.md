# SmartFlow historical review and prospective paper trading

December 2026. Run from the Windows project root with Python 3.12 and the installed time zone database. These commands use no network or broker. They write private local files under the existing ignored research path. Preserve the original reports, account rules, snapshots, reference prices and peer release branches. Keep the hold on nonessential work until the owner revisits profitability.

## Reproduce the private historical review

The study uses the Dec 22 Mac state archive verified by Windows, paired with the 10:15 SEC snapshot. Both inputs rotate. The derived evidence file, referenced transactions, listing sources and quote observations remain local after this. Full re-extraction requires retaining the original matching inputs under the existing retention policy. Use the existing output directory only for an identical replay.

```powershell
python -B -X utf8 -m ops.review_signals data/research-prototype/gateway/backups/state-20261222T030615Z-0cd7a8bd.zip data/research-prototype/performance/20261223 --sec data/research-prototype/gateway/refresh/20261222T021501Z-54e0ce15/snapshots/sec-fccc10084099517e9b6c62d31e4f72c8e8a2669a1f30c4edf6a1cb5485f1bb0d.db --listings data/research-prototype/performance/20261223/listings.json
python -B -X utf8 -m ops.signal_backtest data/research-prototype/performance/20261223 data/research-prototype/performance/20261223/results
```

The first step checks archived report, manifest and review bindings and matches each reviewed retrospective purchase to raw XML, security, class, quantity, value fields and timestamps. Listings require individual review of the original SEC document. Code checks the supplied filing reference and exact transaction evidence. It does not authenticate external filing content. The historical mappings apply only to their transaction windows. Never merge them into current aliases or rewrite research history.

The second step is a dated one-off simulation over the checked [NYSE calendar](https://www.nyse.com/trade/hours-calendars). See the private PROTOCOL.md, REPORT.md, quotes.json and results/inputs.json. The quote inputs are manually reviewed reference observations, not a provider integration or subscription. Never use them for the production outcomes command. The first study includes fresh-only and backlog-inclusive variants, each with and without reconstructed identities. Missing prices halt the calculation. Immature holdings remain marked separately from closed trades. A matched SPY purchase uses each original time slot. Commissions and friction apply to both fills. This is a price-return comparison with hypothetical fractional shares. Quote rounding, liquidity, distributions, taxes, currency and operating costs can change the conclusion.

## Forward-only accounts (original manual enrollment)

The active local paired study now uses [Windows paper automation](PAPER_AUTOMATION.md). Preserve this manual baseline for audit. Do not run a second forward journal or re-enroll.

Already enrolled locally. Do not repeat `--enroll`. The next operator review uses the most recent verified full archive. Run without a quote bundle for a pending status. To mark trades, also pass `--prices` with a verified private bundle and `--aliases` with its exact current reviewed definitions. Follow [the rights and retention steps](SMARTFLOW_AUTOMATION_RUNBOOK.md#free-daily-prices) first. There is no new schedule, external price activation or standing account access.

```powershell
$gateway = 'data/research-prototype/gateway'
$receipt = Get-Content -Encoding utf8 -Raw -LiteralPath "$gateway/last-drain.json" | ConvertFrom-Json
if ($receipt.status -ne 'restore_verified' -or (Get-FileHash -LiteralPath $receipt.archive -Algorithm SHA256).Hash -ne $receipt.sha256) { throw 'Unverified research archive' }
python -B -X utf8 -m ops.signal_paper data/research-prototype/performance/paper $receipt.archive
```

Each account has independent hypothetical USD 10,000 cash, USD 1,000 per position, 10 bp each way and a five-session exit. One uses the first regular open after approval's New York date, the other waits one additional session. Only newly reported, already resolved common-stock accumulation is eligible. No backloading the historical reconstruction. No duplicate entry or overlapping ticker in one account. The benchmark uses the same schedule. Repeated observations revalue the enrolled cohort against the supplied verified bundle and preserve earlier dated readbacks. Do not splice returns across provider revisions. The session calendar covers enrollment through December 2027 and needs review for extraordinary closures. A first live signal and a first completed paper position are distinct from enrollment. A missing bundle cannot establish profit or loss.

For Windows test runs use a `TMPDIR` without a literal # because legacy SQLite URI paths in the existing tests do not escape fragments. Some tests require ordinary hard-link support in the temporary test directory.
