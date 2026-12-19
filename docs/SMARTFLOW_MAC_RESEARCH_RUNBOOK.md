# Mac mini research prototype

Owner approved architecture implementation on 2026-10-08. This is Phase 1:
manual, personal research reports using existing versioned snapshots and the
existing Mac ChatGPT login. It does not authorise the later scheduler, mail,
shared GPT slot, credential changes or collector cutover. The owner separately
approved US research-only raw Form 4 and bounded public SEC company context;
see `SMARTFLOW_US_RESEARCH_REFINEMENT.md`.

## Runtime

- Mac root: `/Users/vortex/Applications/smartflow-research`.
- Own `.venv`: Python 3.11; research code and the reused House/SFC audits use
  only the standard library. Never install into the newsroom environment.
- CLI: `python -m smartflow.research`; `state/research.sqlite3`, cached immutable
  source versions and `state/runs/<run_id>/` belong to this independent runtime.
- Resolve pinned SSH from shared `reference_mac_mini.md`; preserve its host pin.
- The GPT executable is the installed ChatGPT app's bundled `codex` CLI.
  Existing login is used without copying auth or installing an API key.

## Manual operation

Download on the existing Windows operator machine; do not copy its AWS credentials
to Mac. `sync` uses only HEAD and exact VersionId GET on three allowlisted objects.
The research state directory is never a collector DB.

```powershell
cd C:\Users\User\SmartFlow
py -3 -m smartflow.research sync --destination data/research-prototype/snapshots
```

Transfer the snapshot files, their three manifests and the curated `aliases.json`
to the Mac root using the existing pinned SCP route. Then:

```bash
cd /Users/vortex/Applications/smartflow-research
.venv/bin/python -m smartflow.research --state state import --snapshots snapshots
.venv/bin/python -m smartflow.research --state state status
.venv/bin/python -m smartflow.research --state state analyze \
  --aliases aliases.json \
  --news-root /Users/vortex/Applications/hk-civic-newsroom/data \
  --codex /Users/vortex/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex
```

`prepare` produces a deterministic packet without GPT. `analyze` prepares its own
packet. A previously prepared or failed identical packet is not implicitly replayed;
use `status`, examine its evidence, then make an explicit new attempt with a new
cutoff. Default cutoff is current UTC. `status` opens SQLite read-only and works
while another research writer runs; mutations use a non-blocking process lock.
The lock covers this runtime only, not other Mac GPT users. Check the newsroom
is idle before manual model work; shared concurrency remains a Phase 3 item.

## Identity and source rules

Each explicit alias contains `security_key`, `market`, `ticker`, `issuer_cik`,
`sec_titles` (one exact class title only), `valid_from`, `valid_to`, `proof_ids`,
and `company_terms`. `alias-candidates` suggests proof rows but never approves a
mapping. A matching eligible Form 4 proof must fall within the alias period.
Unresolved listings/classes stay separate; Form 144 lacks class proof and remains
separate proposed-sale context. The prototype's curated aliases are operator input,
saved and hashed in each run; they are not a global ticker master.

- Recompute raw canonical JSON hashes, file hashes, FKs and immutable event
  fingerprints. Re-import is idempotent; identity conflict rolls back the import.
- Latest allowlisted parser wins before quality filtering. Never revive an older
  valid version when its newer version has a warning.
- Snapshot delivery freshness is 36 hours, distinct from live collector health.
  Current live health is unknown without a live receipt. At least 99% scheduled
  slot coverage and 99% success in the snapshot's preceding 14 days are required.
- House/SFC reuse their existing read-only semantic audits. House backlog and
  orphan raw evidence must be empty. SFC reporting date must be within ten days;
  rejected raw identities also hold the source. No source gate is auto-relaxed.
- Gate-held individually validated SEC transactions may remain historical
  context. Each record has `source_current_eligible` and `current_window`;
  neither current stance nor actor consensus includes held-source records.
- Form 144 is intent, House amounts are disclosed bounds, and SFC is an anonymous
  position snapshot. Unknown actors never become distinct actors by event ID.
- Five ranked dossiers are bounded to twelve evidence records each. Candidate
  rows enter in order of new current, other current, then history. Within a
  crowded tier preserve sources, actions and actors. The packet and rendered
  report distinguish current and new coverage from the full candidate index.
  Only attached originals support analysis. Bootstrap is not a new-alert flood.
- The report renders follow-up outcomes directly from sealed, dossier-specific
  F records. Analyst text must leave outcomes to that section. Evidence gaps
  can remain open questions. Only an independent bound PASS_WITH_LIMITATIONS
  can advance the research ledger.

## News and GPT boundary

The newsroom connector uses direct read-only SQLite and contained file paths,
never its mutating history CLI. Originals are bounded, hash checked and filtered
by `retrieved_at <= cutoff`. Existing publication manifest/review pins are audited;
unpinned legacy analyses are excluded. Phase 1 gives GPT only verified originals,
not secondary conclusions or unverified history links. Keyword relevance is a
candidate for the new reviewer, not automatic causality. US issuer/earnings/macro
coverage is explicitly incomplete.
Selected verified originals are retained in the task-owned `state/news-cache`,
using content-hash filenames; the newsroom files are never rewritten.

Analyst and reviewer run in separate ephemeral CLI threads, with read-only sandbox,
ignored user configuration, disabled tool features/web search/host skill discovery
and a reduced child environment. Any tool item, incomplete execution, timeout,
unknown citation, numeric prose or invalid structured output fails closed.
The installed alpha CLI emits a known diagnostic when Code Mode is disabled.
Only that exact capability-disabled message is allowlisted and recorded separately;
unknown diagnostics and all tool items still reject the run.
CLI receipts record requested model, usage, duration, thread ID and observed tool
count, without raw execution logs or credentials. These are configured CLI controls
and observed receipts, not proof of independent OS or account isolation.

The reviewer must bind the exact pack, analysis and final report hashes and return
`PASS_WITH_LIMITATIONS`. At most one correction and a 45-minute total budget.
Reject/timeout does not advance analyzed evidence, theses or questions. Approval
pins the complete run manifest in SQLite; loading prior approved research verifies
all referenced files. No command sends mail or starts a scheduler.

## Verification and recovery

```powershell
py -3 -X utf8 -m ops.verify_research_prototype
py -3 -m unittest discover -s tests
py -3 -m compileall -q smartflow/research ops/verify_research_prototype.py
```

The disposable rehearsal checks exact-version import/replay, read-only sources,
realistic cross-source contradiction, actor dedup, class separation, future intent,
hash conflicts, stale healthy snapshots, news cutoff/hash, malformed model/review,
blocked review preserving history, and tamper rejection for approved history.
It invokes neither a real model nor external services. The manual Mac report
provides the separate actual analyst/reviewer verification.

Retain a consistent SQLite backup plus all immutable run files and the exact
source snapshots referenced by imports. The first prototype retains these inputs
on Windows and Mac; do not delete caches or old evidence automatically. A formal
off-host schedule/retention/restore service is a separately approved Phase 3 change.
To stop the prototype, stop its manually launched research process; there is no
new background service. Preserve failed runs and the ledger for reconciliation.

## US refinement operation

On Windows, `fetch-context --aliases <aliases.json> --destination <new-bundle>
--contact <public-email>` downloads bounded keyless SEC company originals. Use
a new destination; preserve existing bundles. Transfer the complete hash-pinned
bundle and the matching aliases to Mac. Add `--company-context <bundle>` to manual
`prepare`/`analyze`. It checks cutoff, issuer/metadata, raw/text/quote hashes and
seals all originals inside the approved run manifest.

The v2 report opens with compact hypotheses and includes filing-level insider
roles/plan/footnotes/holdings, company evidence, counterevidence, invalidation and
next evidence. Old v1 approved histories remain immutable. Licensed prices and
complete earnings exhibits/calendar/macro are still not imported.

## First real acceptance — 2026-10-08

- Runtime release: `9d1e53f5b68f761b38cdbbbda82aed65eaadb313`; thirteen
  runtime file hashes match the committed Windows release, pinned in Mac `release.json`.
- Report: `state/runs/Rab0e08c393cb053cf913389f/REPORT.md`.
- Pack SHA-256: `ab0e08c393cb053cf913389f6fd2c8307edd2a334acbd4dd8c5902e125e4ad35`.
- Report SHA-256: `6cbf6508441ac0b45d787273d6364a1cf22923e04707dfdd5f9de2aa27034548`.
- Formal verdict: `PASS_WITH_LIMITATIONS`; analyst/reviewer different thread IDs,
  zero actual tool items; 86.203/49.385 seconds, no correction.
- Successful roles: input tokens 22,845/37,560; output tokens 5,582/2,579;
  recorded reasoning tokens 1,397/1,935. Initial rejected run and tiny CLI canaries
  also consumed subscription allowance; these figures describe the successful pair.
- 73,549 imported events, three exact-version snapshots, 249 candidates/five
  reviewed dossiers, fifteen persisted questions. SEC/House historical joins for
  AAPL/AMAT; unresolved MSFT/HD/GOOGL classes stay separate.
- House: 336/336 successful runs, zero audit semantic errors/raw orphans/backlog.
  SEC Form4: 95.07% and 106 raw-only filings; Form144: 97.02%. Both HOLD.
  SFC snapshot Oct4 and reporting date Sep25 are stale; HOLD.
- News import audits one pinned publication and excludes six legacy/unpinned ones;
  zero matching originals for these dossiers. No complete US news coverage claimed.
- Windows copy: `data/research-prototype/mac-runs/Rab0e08c393cb053cf913389f/`.
- Consistent state backup: `data/research-prototype/mac-state-backup.zip`,
  SHA-256 `b1415c44ba94285d680299809c162ef9c02f28448c3606cdf9f3c61abec915c1`.
  This archive excludes source snapshot caches; retain the three verified input DBs
  alongside it. A disposable Windows restore with those exact cache files passed
  `quick_check`, counts, all approved artifact hashes and prior-thesis loading.
- One initial execution was held because two CLI capability warnings were
  incorrectly classified as tool items. Its failed run is preserved; exact diagnostic
  classification was verified with real canaries and negative simulated tool/error
  events. The corrected successful run is a separate identity.

## US refinement acceptance — 2026-10-08

- Isolated runtime release: `2668ee629a9258fb3b64810fcd5cb52c7fd6cc72`.
  All sixteen runtime file hashes match committed source; no production deployment.
- Final report: `state/runs/R1a0a2aeee56c8bbc9a40ba7e/REPORT.md`.
  Cutoff 2026-10-08T03:53:00Z; approved 03:54:29Z / 11:54:29 HKT.
- Pack SHA-256: `1a0a2aeee56c8bbc9a40ba7ed8f4fa1a94e3ead70b7fb1ca4d482634c8648e4e`.
- Report SHA-256: `1b52441f0d18233c7e999dcc82995be99ceb9a8d87bba6e681784d45802926ae`.
- Manifest SHA-256: `891a4d08ab976e6cb19c3d3568a6774130642e00db017d44e69b95fd1a3f0b09`.
  All 43 sealed files, original extraction/quotes/metadata and local model validators
  verify. Serialized PACK/ANALYSIS reproduce identical REPORT bytes.
- Formal verdict `PASS_WITH_LIMITATIONS`, zero corrections on the final pair,
  distinct analyst/reviewer threads and zero tool items. Duration 60.177/26.070 seconds.
  Input tokens 44,728/71,456; output 6,677/1,326; recorded reasoning 871/901.
  These figures cover the final successful pair only; earlier refinement runs and
  one narrative correction also consumed subscription allowance and are retained.
- Four resolved dossiers: AAPL/MSFT/HD `CONTESTED`, AMAT `WATCH`; GOOGL remains
  `INSUFFICIENT_EVIDENCE` with unresolved class identity. Nine selected Form 4 rows
  match their raw XML contract; eight company documents cover the four resolved
  dossiers. The full verified bundle contains fourteen documents for seven aliases.
- No newly imported trades or changed company originals in this continuity run.
  Twenty-eight pending research questions persist; no automatic execution/delivery.
- SEC gates remain Form4 95.07% / Form144 97.02% HOLD; SFC stays stale HOLD.
  Company originals are bounded excerpts, not complete earnings/calendar/news.
  Prices/volume/returns remain unavailable because no verified licensed route exists.
- Consistent backup on Mac: `exports/20261008-us-refinement-state.zip`; Windows:
  `data/research-prototype/mac-state-backup-us-20261008.zip`.
  Size 27,964,078 bytes; SHA-256
  `68858c0a26d7be7e2ddf675f80069456b3239a03253d45a292fb5b6989a0b92e`.
  A disposable restore with the three retained input snapshots passes quick_check,
  FKs, 73,549-event count, all four approved manifests and all five latest theses
  plus their verified previous packets. Snapshot caches remain separately retained.
- Runtime staging archives and verified preview copies created by this task were
  removed; original bundles, failed/prepared reports, release history and backups remain.
  Newsroom LaunchAgent remains idle; auth/services/collectors/mail were unchanged.
