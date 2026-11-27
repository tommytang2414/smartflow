# AI Handoff

## Legacy VPS daily runner and dated DB backup fixed (audit R29) — 2026-11-28 HKT (Claude)

- Cause: `~/SmartFlow/smartflow_vps.sh` on the VPS (legacy checkout `master` @ `d9ba3fb`) is mode 664, so the 06:00 UTC cron line failed with `Permission denied` every day since 2026-07-22 and its `&&` chain skipped the dated S3 upload. The bare `aws` there would also have failed: it lives in `/usr/local/bin`, which cron's PATH lacks.
- Fix (owner approved 2026-11-27): only crontab line 1 changed, to the line in `ops/legacy-vps-daily-cron.txt`. It runs the runner with `/bin/bash`, always attempts `/usr/local/bin/aws s3 cp` to `s3://smartflow-tommy-db/YYYYMMDD/smartflow.db`, and appends a JSON block with `"status": "success"|"failed"` to `~/SmartFlow/logs/daily-backup.log`. Git records the script as 100755; the VPS file mode was left as is (the line no longer depends on it).
- Before-state: crontab sha256 `5fe3a2f2…`, scheduler PID 2562 (started by hand during R04b). Backups: `~/SmartFlow-shadow/backups/AUDIT-R29-20261127T193300Z/` on the VPS and `backups/AUDIT-R29-20261127T193300Z/` here (gitignored). Rollback: `crontab <that dir>/crontab.before`.
- Verified before install: dry runs under a cron-like env (`PATH=/usr/bin:/bin`, `/bin/sh`) for runner failure, success and upload failure all wrote the expected block.
- Next: verify the 2026-11-28 06:00 UTC run (cron.log runner start, new scheduler PID, new `20261128/smartflow.db`, `success` block).
- Not touched (follow-ups): `0 7 * * * ~/SmartFlow/cleanup_logs.sh` fails daily because the script does not exist on the VPS. Dated root prefixes have no lifecycle rule (about 200 MB per day, kept forever). Watchtower can watch `daily-backup.log` with its existing `json_log` check (see below once verified).

## Mac disk full; old backups removed on owner approval — 2026-11-23 HKT (Claude)

- Cause: `operations.backup()` writes a full `state-*.zip` (now about 2.5 GiB) every run, and refresh leaves every inbox bundle on the Mac. Nothing prunes either. The Mac data volume filled on 11-19: backup `backup_OSError`, a corrupt partial zip, and the daily/weekly/Refresh/Drain jobs failing since then.
- The owner approved the manifest at `C:/Users/User/docs/reviews/2026-11-23-mac-mini-disk-full/MANIFEST.md`. On the Mac, 47 zips and 34 inbox bundles were permanently removed (free space 117 MiB to 71 GiB). On Windows, 37 `gateway/backups` zips and 72 `gateway/refresh` entries went to the Recycle Bin. Kept: `state/`, the 11-18 zip (both hosts, `restore_verified`), the 11-18 inbox bundle, all receipts.
- Retention fix committed (`a7c7831`, `672a180`) and deployed as Mac overlay `672a180` (receipts in `exports/repair-20261123-retention`). Mac keeps 3 zips/inbox bundles; Windows keeps 3 refresh entries and 7 backup zips. Prototype/readiness PASS on both hosts; 182 tests PASS.
- Next: check today's ordinary 10:15 Refresh, 11:00 cycle and the following Drain for recovery. The `sec_form144` gate hold is separate. Meme run snapshots (33 GiB) await an owner decision.

## Form 144 gate hold diagnosed; collector retry deployed — 2026-11-08 HKT (Claude)

- Cause of `source_gate_regressed:sec_form144` (Mac cycles since 11-06): 6 SEC errors in the 14-day window (4 feed `ReadTimeout`s on 11-04/05), so reliability was about 98.2%, below the 99% gate. Coverage was complete; no code fault.
- `2b6023c` (this branch) and cherry-pick `b38ee66` on `hotfix/sec-transient-retry` (based on the deployed `50cdced`): one 10 s retry for transport errors and HTTP 429/5xx; 4xx and auth errors still fail at once. 182/182 tests pass locally and on the VPS.
- Deployed to `/home/ubuntu/SmartFlow-shadow` as detached `b38ee66` under `sec-shadow.lock`. Backup with crontab, previous HEAD and DB: `backups/AUDIT-R12-20261107T192320Z/`. Cron unchanged. Rollback: `git checkout --detach 50cdced` under the lock.
- The existing failures still age out of the window: the gate should return to PASS about 2026-11-18 20:00 UTC. The fix prevents new isolated timeouts from extending that.
- `b789331`: gws mail calls now use `CREATE_NO_WINDOW`.
- Drain re-enabled 2026-11-08 14:44 HKT on owner approval. The action is now `pythonw.exe`; arguments, trigger and principal are unchanged. Task XML before and after is in `data/research-prototype/gateway/repair-20261108`. The manual run returned 0 and sent the 3 queued alerts (recovery 11-05, fault 11-06, weekly 11-07). Each ledger is `sent` with a Gmail ID, and the status is `restore_verified`.
- VPS check at 06:45 UTC on 11-08: all runs since the deploy succeeded (form144 11, form4 137, first form144 at 20:02 UTC on 11-07).

## Windowless refresh restored — 2026-11-05 HKT

- Owner requested data refresh recovery. Branch `feat/smartflow-mac-research`;
  current commit resolves through Git. Re-enabled only `SmartFlowResearchRefresh`
  at 10:15 HKT with `pythonw.exe`, hidden console children and `--data-only`.
  Drain stays disabled. Task XML before and after in
  `data/research-prototype/gateway/repair-20261105`.
- The actual task returned exit 0 and published bundle `20261104T175316Z-3e91859b`
  at 01:55:43 HKT. Mac independently verified the archive and all 68 hashes,
  24 company documents and all three S3 snapshots against the 11:00 freshness
  cutoff. Receipt `exports/repair-20261105/inbox-verification.json` on Mac.
- Readiness, prototype, PowerShell syntax and data-only success/failure no-mail
  checks passed. Next check the ordinary 10:15 refresh and 11:00 research cycle.
  Previous failed cycles and source/reviewer gates remain authoritative.

## Owner stopped Windows console tasks —2026-11-01

- Entry branch feat/smartflow-mac-research/cb5f6f2, clean and aligned with upstream. Owner explicitly requested checking/stopping other CMD-launching scheduled tasks. Both SmartFlowResearchRefresh and SmartFlowResearchDrain used interactive console Python without a hidden launcher; disabled and stopped via Windows ScheduledTasks cmdlets.
- Verified State=Disabled/Enabled=false for both and no gateway processes. Original task XML and before-state saved under C:\Users\User\docs\personal-device-audits\Console-task-audit-2026-11-01. Guidance/runbook updated; no application source change or application test/build needed.
- Windows input refresh, off-host backup retrieval/validation and queued self-mail delivery are paused. No manual gateway run, mail, database/credential/runtime or Mac scheduler change. This is not a full SmartFlow shutdown. Preserve pending outbox and all existing evidence.
- Next: leave both Windows tasks disabled until new owner direction. Any future restart must assess input freshness, pending delivery identities and backup gap before resuming; never replay sends blindly.

## Operational repair acceptance —2026-10-25 21:21HKT
- Read-only actual cycle verification: normalOct25 11:00:04 run completed11:02:31HKT, statusapproved/reviewPASS_WITH_LIMITATIONS. The reader-v3 connector repair21232fb therefore passed the next scheduled research flow, not only the isolated connector check. No extra model run or send triggered for acceptance.
- User-approved independent Meme continuation is handled in its own repository; original news/data/evaluators and SmartFlow source/credentials/schedules remain separate. Prior repair records below retain exact code/tests/backups.

## Latest repair — 2026-10-25 09:04 HKT
- Branch feat/smartflow-mac-research; production code21232fb, documentation HEAD resolves through Git. User requested repair of news/SmartFlow/Meme; main sole writer, two read-only diagnostic agents.
- Root cause: reader-v3 adds reader-status.json to frozen submissions; connector still expected reader-v2 set and stopped with news_frozen_artifact_set_mismatch. Conditional exact required artifact fixes compatibility without skipping any pin/hash/review.
- Windows178tests + prototype/readiness and independent review PASS. Actual Mac candidate prototype PASS; normal deployed connector verifies16trusted/6legacy for12aliases, source DB unchanged. No model needed for this verification; next normal11:00 cycle is separate operational acceptance.
- Deployed under news daily/collection and SmartFlow research writer locks. Before code/release and both SQLite backups in exports/repair-20261025/before; deployment.json/post-deployment.json retain hashes. SmartFlow DB and5331news evidence/control files unchanged. News script0b8e2ef also deployed live/cold by main; existing sources/auth/schedules/reservations preserved.
- No forced research cycle, mail or old failure rewrite. Meme provider_halt recovery requires separate locked-cohort decision; no Meme production changes yet.
- Exact next: observe11:00 normal SmartFlow cycle; distinguish any new source/reviewer failure from repaired connector. Do not reset prior reservations or replay pending sends.

## Current state — 2026-10-18 23:12HKT
- User's four-identity repair and targeted analysis COMPLETE. Broader all-five
  readiness goal remains incomplete/blocked; do not mark it complete.
- Branch feat/smartflow-mac-research; runtimebe69fbaa4df0ab30fe31bd0b7f4e1818bd526d20,
 29hashes verified. Model report source88677de; successor only adds config backup.
  Current docs HEAD resolves through Git. No foreign edits, auth/IAM/credentials,
  upstream/legacy/otherproject changes, or requested report mail.

## Delivered / verified
- ReportR017f8bddd3f02aa3fc15d1a9, cutoff2026-10-18T14:58:47Z,
  PASS_WITH_LIMITATIONS. SHA58949e4ec20b14a202f85cec52c56120e253039ddbfcca1519ae53e437331f65.
  Exact pack/analysis/report review hashes, distinct role threads and zero tool
  calls verified. Local complete report/originals and audit:
  data/research-prototype/identity-20261018/R017f8bddd3f02aa3fc15d1a9/REPORT.md
  and parent final-verification.json. Report tab queued in Codex.
- FERG/Ferguson CIK2011641 Common Stock; AMBQ/Ambiq CIK1500412 Common Stock;
  BMBL/Bumble CIK1830043 ClassA; PCQ/PIMCO California Municipal Income Fund
  CIK1140411 Common Shares, CLOSED_END_FUND/CONTEXT_ONLY.12canonical aliases and
  exact SEC proof audit now versioned under config/. Previous8 retained.
- FERG/AMBQ plan-linked sales do not establish new discretionary bearish action.
  BMBL affiliated owners/repeated filings/forwards are not independent sellers or
  net outflow; merger conditional. PCQ NAV/discount/distribution gaps remain.
-178tests/4subtests and prototype10/readiness12categories PASS on Windows/Mac.
  Fresh Windows full restore1933files/9approved manifests/124follow-up results/
  source hashes/SQLite/FKs/canonical config hashes PASS.87questions pending.
- Exact archive retained locally in identity evidence root:
  state-20261018T150707Z-88578e1d.zip549745900bytes,
  SHA1a1fc04629e7fa94f6b13568b18be3e20c45c896e15093481160eb5d558aa743.
  Automatic model-budget ledger unchanged; actual human owner-review count0.
- Mac authoritative own.venv/state; rollback code/release/state retained under
  exports/identity-before-20261018T143806Z. Exact receipts/hashes in readiness release.
  Final sealed68file inbox/identity-final-20261018T145818Z includes24originals
  across12aliases, eight for these4targets. Existing schedule/slot unchanged.
- Windows refresh action now canonical config path; parsed before/after XML proves
  unchanged principal/triggers/settings/command/working directory. Saved locally.

## Failures preserved / constraints
- R334224dfa69045d6ea4b7daa and R3ecde7abcc795c58063ce9dc stay needs_attention;
  raw outputs, reviews and backups intact. Valid inline EIDs now distinguished
  from numeric claims; unknown IDs/amounts/trade commands still reject. Selected
  history note and fund/counterproof citations fixed before successful fresh run.
- First manual attempt executed32due checks; replacements did not repeat them.
  PARTIAL/UNKNOWN stay pending; old unresolved theses/tasks not auto-merged.
- Extra S3 exact-version GET timed out180s. Used verified Oct18morning snapshots
  within unchanged36h gate, actual generated times retained. All4snapshot gates
  PASS at report cutoff, Form499.28%; no live-health claim. Failure receipt retained.
- Own outputs stay in ignored identity evidence root; temporary restore/known empty
  stderr outputs removed. Raw/history/backups retained; no archive pruning.

## Exact next step
- Requested work is complete. For further work reread actual receipts first.
  If owner explicitly reviews exact new report, record one real HKT date with
  owner-review; this implementation request is not a human acceptance receipt.
- Free TwelveData account/key/use/retention rights still absent. No real prices/
  volume/benchmark returns/fullUSnews/calendar/complete earnings exhibits or alpha.
  No key requests in chat/auth setup; existing account question remains unanswered.
- Seven actual human acceptance dates required before automatic research mail;
  count0, weekly statusonly. Alias validity endsNov1; renew with exact eligible
  issuer/class proof, no blind extension/ticker join. Other unknowns remain outside
  this requested repair. Keep source14day99%/semantic/freshness gates.
- Windowsrefresh10:15/drainhourly:25, Macdaily11:00/weeklySaturday12:00, awake/login/
  LAN dependencies and shared4tool GPTslot retained. ShadowVPS50cdced and legacy
  reporter untouched. See docs/SMARTFLOW_READINESS_RELEASE.md / AUTOMATION_RUNBOOK.

## Prior DevSecOps work completed and verified
- Real base/head dependency finding diff, raw audits/exit codes and PASS/FINDINGS/SCAN_ERROR evidence.
- No fabricated empty output. Strict malformed SARIF, incomplete build and failed effectiveness handling.
- All five disposable canary checks passed: secret, SAST, new dependency, scanner failure, captured build failure.
- 12 offline evidence regression tests and actionlint passed. Production source/dependencies not changed.
- 174 application tests and compile passed; dependency source target remains unlocked and is NOT production parity.

## Decisions / constraints
- No enforcement, branch protection, deployment, provider revocation or other credential changes.
- Keep the draft observation PR open. Historical Sept 2 runs remain evidence but did not prove effectiveness.
  Corrected-control acceptance starts Sept 5; full 14 days ends no earlier than 2026-09-19 04:03 HKT.
- Do not change AWS/VPS, database, reporting or production secrets.

## Prior DevSecOps next step
- Collect real non-blocking PR evidence through the full corrected-control window, preserving raw artifacts.
- After the elapsed window, validate duration/p95/false-positive metrics and present enforcement separately.
- DevOps-Scanner assessments/approved-uplift-milestone-20260905.md records the milestone and exclusions.
