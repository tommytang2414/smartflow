# Dependency inventory — 28 November 2026

`requirements.lock` records 36 package/version records; universal root collector source resolution with Python3.10 minimum.

The Mac research stdlib lane, separately pinned House audit lane and Lambda runtime-provided boto3 remain separate. This source candidate was not installed on Windows, VPS, Mac or Lambda; do not treat it as deployed composition.

The lock includes exact versions and distribution hashes. It was generated with uv pip compile, public PyPI metadata, --no-build and no target-code execution. Source requirements were snapshotted before resolution. The scanner-source-sha256 header binds the raw bytes of the sibling .txt declaration; after any declaration edit or line-ending conversion, regenerate and reverify the binding. Scanner preserves package findings but reports partial coverage on binding drift. Retain platform and source-versus-runtime distinctions when updating.

Verification: resolution succeeded; Scanner parsed every locked package with zero unsupported/unpinned entries. No package was installed into an application environment. Private resolution logs, source snapshots and receipts are retained by DEV-01 under DevOps-Scanner/evidence/inventory-closure-20261128. uv acquired its managed Python3.11 resolver runtime while resolving the separate WinWin profile; no application interpreter was replaced.

These are source inventory closure results, not proof of safe dependencies, complete dynamic/system dependencies, current deployment parity or remediation. Application execution and production acceptance remain separate.

The two declared requirements files use scoped LF attributes so Git and working-tree source hashes remain identical across supported checkouts.
