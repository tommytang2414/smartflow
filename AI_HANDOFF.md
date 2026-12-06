# AI Handoff

Updated 2026-11-28 HKT by SEC-02, native chat 01a21e7f-4b91-7462-8740-e4484f3eb6b8. Branch feat/smartflow-mac-research, baseline 4bbb574; Git HEAD is authoritative. No other work ownership transferred. Previous detailed handoff is retained in Git at 4bbb574:AI_HANDOFF.md and the referenced runbooks/receipts.

Applied the approved AWS routine release entrypoint and explicit default-profile snapshot reader. See ops/AWS_ROUTINE_RELEASE.md. Actual UpdateFunctionCode DryRun, three versioned snapshot HEAD reads and installed-source synthetic cold/cache/identity/hash/version checks passed. No Lambda application code, Mac runtime, credentials, database, schedule or mail delivery changed.

Two account IAM policies are staged unattached. Independent Owner login is required for activation; restricted full downloads and natural refresh acceptance remain pending. Canonical rollout/card: C:/Users/User/ai-cloud-security-reviewer/AWS_ACCESS_ROLLOUT.md. Owner provisioning and Short Alpha packaging gates are separate.

Preserved prior operational state: Mac research production includes retention overlay 672a180; source contracts, identity evidence, 14-day reliability and semantic/freshness gates remain. Windows Refresh 10:15 and hourly Drain are enabled by live task readback; older AGENTS wording about disabled Drain is historical. ShortAlphaDaily is disabled. Mac cycle/delivery/shared-model-slot rules remain in docs/SMARTFLOW_AUTOMATION_RUNBOOK.md and docs/SMARTFLOW_READINESS_RELEASE.md.

Existing follow-ups stay open: investigate missing cleanup_logs.sh only under its separate scope. Confirm natural refresh/cycle/drain recovery after disk-retention repair. Form144 gate/retry history and unresolved provider/price/human-acceptance limitations remain in the previous handoff and release records.

R29 legacy VPS daily runner verified 2026-12-06 HKT (Claude): eight natural 06:00 UTC runs, 2026-11-28 to 12-05, each wrote `"status": "success"` (runner and upload exit 0) to ~/SmartFlow/logs/daily-backup.log. cron.log shows each runner start, the PID handover (2562 -> 82924 on 11-28; 499385 since 12-05) and `upload: ... to s3://smartflow-tommy-db/YYYYMMDD/smartflow.db`. Crontab hash unchanged since install. Windows can no longer list/head the bucket (explicit deny in CodexRoutineGuardrails-20261128), so S3 evidence is the VPS CLI receipt. Open follow-ups: Watchtower `json_log` probe on daily-backup.log (monitor project), lifecycle for dated root prefixes, missing cleanup_logs.sh.

Next for SEC-02: complete Owner IAM cutover, exact-version/hash download acceptance, and natural consumer-cycle observation. Do not rerun full ingestion/mail or copy AWS credentials to Mac merely to test access.

28 November DEV-01: added source inventory lock; see DEPENDENCY_INVENTORY.md. Resolution/parser verified; no installation or deployment. Existing runtime gates remain.
