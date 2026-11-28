# Routine AWS code release

This entrypoint updates only smartflow-report in Singapore using the existing default identity.
Default mode is offline packaging: `py -3 -B ops/deploy_lambda.py --mode package`.
It packages exactly lambda/lambda_function.py, lambda/beta_report.py and lambda/owner_brief.py.
The Python 3.12 syntax check is not Linux/runtime/application acceptance; runtime boto3 remains unpinned.

After an approved release, --mode check performs AWS DryRun; --mode apply requires
--expected-code-sha256 <reviewed-hex> and --backup-dir <new-directory-under-.aws-release>.
The script preserves and validates the previous ZIP, checks full available context twice,
uses RevisionId with Publish=False, and verifies code/context afterward without invocation.
No IAM, environment, public-policy, trigger or resource creation happens in this path.
On error preserve release.json and previous.zip; no automatic retry/escalation/rollback.
A code rollback uses the verified previous ZIP and current verified RevisionId; it does not undo sent mail or data writes.
Owner changes must not overlap a release. IAM scopes the API/function, not every UpdateFunctionCode parameter.
