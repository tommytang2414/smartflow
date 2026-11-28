"""Review draft: default is offline packaging; check/apply require explicit modes."""
from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import urllib.request
from urllib.parse import urlsplit
import zipfile

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

SPEC = {
    "function": "smartflow-report",
    "role": "smartflow-lambda-role",
    "runtime": "python3.12",
    "files": {
        "lambda/lambda_function.py": "lambda_function.py",
        "lambda/beta_report.py": "beta_report.py",
        "lambda/owner_brief.py": "owner_brief.py"
    }
}
ACCOUNT = "760981412816"
REGION = "ap-southeast-1"
CALLER = f"arn:aws:iam::{ACCOUNT}:user/claude-agent"
ROOT = Path(__file__).resolve().parents[1]
MAX_ZIP = 50 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode())


def safe_source(root, relative):
    path = root / relative
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Source escapes project root")
    for part in [path, *path.parents]:
        info = part.lstat()
        if part.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("Reparse/symlink source is not allowed")
        if part == root:
            break
    return path.read_bytes()


def package(root, artifact=None, manifest_path=None):
    if SPEC["files"]:
        if artifact or manifest_path:
            raise ValueError("This project packages only its exact source manifest")
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
            for relative, member in sorted(SPEC["files"].items()):
                data = safe_source(root, relative)
                ast.parse(data, filename=relative, feature_version=tuple(map(int, SPEC["runtime"].removeprefix("python").split("."))))
                info = zipfile.ZipInfo(member, (2020, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data)
        return output.getvalue(), None
    if not artifact or not manifest_path:
        raise ValueError("BLOCKED_FOR_DEPLOY: Short Alpha requires a verified Linux package and release manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (manifest.get("status") != "VERIFIED" or manifest.get("function") != SPEC["function"]
            or manifest.get("runtime") != SPEC["runtime"]
            or manifest.get("architecture") not in ("x86_64", "arm64")):
        raise ValueError("Short Alpha parity/build gate is not complete")
    for field in ("artifact_sha256", "live_baseline_sha256", "dependency_lock_sha256"):
        value = manifest.get(field, "")
        if len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError("Missing verified artifact/baseline/lock hash")
    if not manifest.get("linux_import_evidence") or not manifest.get("live_parity_evidence"):
        raise ValueError("Missing Linux import and live-parity evidence references")
    code = artifact.read_bytes()
    if len(code) > MAX_ZIP or digest(code) != manifest["artifact_sha256"]:
        raise ValueError("Artifact size/hash mismatch")
    members = manifest.get("members", {})
    if "lambda_function.py" not in members or not any(n.startswith("src/") for n in members):
        raise ValueError("Incomplete application manifest")
    with zipfile.ZipFile(io.BytesIO(code)) as archive:
        entries = archive.infolist()
        if any(item.is_dir() for item in entries):
            raise ValueError("Explicit ZIP directory entries are not accepted")
        if len(entries) != len(members) or {item.filename for item in entries} != set(members):
            raise ValueError("Unexpected or duplicate ZIP member")
        if sum(item.file_size for item in entries) > 250 * 1024 * 1024:
            raise ValueError("Uncompressed package too large")
        for item in entries:
            path = PurePosixPath(item.filename)
            if (str(path) != item.filename or path.is_absolute() or ".." in path.parts or "\\" in item.filename
                    or any(part in (".aws", ".ssh") or part.startswith(".env") for part in path.parts)
                    or path.name == "env_update.json"
                    or path.suffix.lower() in (".pyd", ".dll", ".pem", ".key", ".db", ".sqlite", ".sqlite3")
                    or stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG)):
                raise ValueError("Forbidden ZIP member")
            if digest(archive.read(item)) != members[item.filename]:
                raise ValueError("ZIP member hash mismatch")
    return code, manifest


def client(session, service):
    return session.client(service, config=Config(ignore_configured_endpoint_urls=True,
                          connect_timeout=10, read_timeout=60, retries={"total_max_attempts": 1}))


def config_fingerprint(config):
    transient = {"CodeSha256", "CodeSize", "LastModified", "RevisionId", "LastUpdateStatus",
                 "LastUpdateStatusReason", "LastUpdateStatusReasonCode",
                 "State", "StateReason", "StateReasonCode", "ResponseMetadata"}
    return fingerprint({k: v for k, v in config.items() if k not in transient})


def inspect_target(session):
    lam, iam = client(session, "lambda"), client(session, "iam")
    full = lam.get_function(FunctionName=SPEC["function"])
    cfg = full["Configuration"]
    if full.get("TagsError") or cfg.get("Environment", {}).get("Error"):
        raise ValueError("Incomplete function tags/environment read")
    expected_arn = f"arn:aws:lambda:{REGION}:{ACCOUNT}:function:{SPEC['function']}"
    expected_role = f"arn:aws:iam::{ACCOUNT}:role/{SPEC['role']}"
    if (cfg.get("FunctionArn") != expected_arn or cfg.get("Role") != expected_role
            or cfg.get("Runtime") != SPEC["runtime"] or cfg.get("Handler") != "lambda_function.handler"
            or cfg.get("PackageType", "Zip") != "Zip" or cfg.get("Version") != "$LATEST"
            or cfg.get("State") != "Active" or cfg.get("LastUpdateStatus") != "Successful"
            or not cfg.get("RevisionId") or cfg.get("Architectures") not in (["x86_64"], ["arm64"])
            or cfg.get("Layers") or cfg.get("VpcConfig", {}).get("VpcId")
            or cfg.get("FileSystemConfigs") or cfg.get("DeadLetterConfig", {}).get("TargetArn")):
        raise ValueError("Unexpected function configuration; Owner review required")
    role = iam.get_role(RoleName=SPEC["role"])["Role"]
    role_tag_page = iam.list_role_tags(RoleName=SPEC["role"])
    if role_tag_page.get("IsTruncated"):
        raise ValueError("Unexpected truncated role tags")
    role_tags = role_tag_page["Tags"]
    attached = iam.list_attached_role_policies(RoleName=SPEC["role"])
    inline = iam.list_role_policies(RoleName=SPEC["role"])
    if attached.get("IsTruncated") or inline.get("IsTruncated"):
        raise ValueError("Unexpected truncated role inventory")
    policies = {name: iam.get_role_policy(RoleName=SPEC["role"], PolicyName=name)["PolicyDocument"]
                for name in sorted(inline["PolicyNames"])}
    role_state = {"arn": role["Arn"], "trust": role["AssumeRolePolicyDocument"],
                  "boundary": role.get("PermissionsBoundary"), "tags": sorted(role_tags, key=lambda t: t["Key"]),
                  "attached": sorted(attached["AttachedPolicies"], key=lambda p: p["PolicyArn"]), "inline": policies}
    if role["Arn"] != expected_role:
        raise ValueError("Unexpected runtime role")
    details = {"configuration": config_fingerprint(cfg), "tags": fingerprint(full.get("Tags", {})),
               "role": fingerprint(role_state)}
    if SPEC["function"] == "meal-log-mobile-gateway":
        details["gateway"] = gateway_checks(session, full, role_state)
    return full, details


def gateway_checks(session, full, role_state):
    tags = {"Project": "meal-log", "Purpose": "native-sync"}
    rt = {t["Key"]: t["Value"] for t in role_state["tags"]}
    if any(full.get("Tags", {}).get(k) != v or rt.get(k) != v for k, v in tags.items()):
        raise ValueError("Gateway ownership mismatch")
    expected_trust = [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]
    if role_state["trust"].get("Statement") != expected_trust or role_state["boundary"] or role_state["attached"]:
        raise ValueError("Unexpected gateway role trust/boundary/managed policies")
    policies = role_state["inline"]
    expected = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": ["dynamodb:UpdateItem"],
                "Resource": f"arn:aws:dynamodb:{REGION}:{ACCOUNT}:table/meal-log-gateway-rate-limits",
                "Condition": {"ForAnyValue:StringEquals": {"dynamodb:EnclosingOperation": ["TransactWriteItems"]}}}]}
    if set(policies) != {"own-lambda-logs", "gateway-rate-limits"} or policies["gateway-rate-limits"] != expected:
        raise ValueError("Unexpected gateway inline policies")
    expected_logs = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow",
                     "Action": ["logs:CreateLogStream", "logs:PutLogEvents"],
                     "Resource": f"arn:aws:logs:{REGION}:{ACCOUNT}:log-group:/aws/lambda/{SPEC['function']}:*"}]}
    if policies["own-lambda-logs"] != expected_logs:
        raise ValueError("Unexpected gateway logging permissions")
    log_tags = client(session, "logs").list_tags_log_group(logGroupName="/aws/lambda/" + SPEC["function"])["tags"]
    if log_tags.get("Project") != "meal-log":
        raise ValueError("Unexpected log group ownership")
    dynamo = client(session, "dynamodb")
    table = dynamo.describe_table(TableName="meal-log-gateway-rate-limits")["Table"]
    ttl = dynamo.describe_time_to_live(TableName="meal-log-gateway-rate-limits")["TimeToLiveDescription"]
    table_tags = dynamo.list_tags_of_resource(ResourceArn=table["TableArn"])["Tags"]
    if (table["TableStatus"] != "ACTIVE"
            or table.get("OnDemandThroughput") != {"MaxReadRequestUnits": 1, "MaxWriteRequestUnits": 100}
            or ttl.get("AttributeName") != "expiresAt" or ttl.get("TimeToLiveStatus") not in ("ENABLED", "ENABLING")
            or any({t["Key"]: t["Value"] for t in table_tags}.get(k) != v for k, v in tags.items())):
        raise ValueError("Unexpected limiter state")
    lam = client(session, "lambda")
    url = lam.get_function_url_config(FunctionName=SPEC["function"])
    if url.get("AuthType") != "NONE" or url.get("InvokeMode") != "BUFFERED":
        raise ValueError("Unexpected gateway URL authentication/mode")
    policy = json.loads(lam.get_policy(FunctionName=SPEC["function"])["Policy"])
    required = {"public-url-application-auth": ("lambda:InvokeFunctionUrl", {"StringEquals": {"lambda:FunctionUrlAuthType": "NONE"}}),
                "invoke-only-via-url": ("lambda:InvokeFunction", {"Bool": {"lambda:InvokedViaFunctionUrl": "true"}})}
    if {s.get("Sid") for s in policy.get("Statement", [])} != set(required):
        raise ValueError("Unexpected gateway public policy statements")
    for statement in policy["Statement"]:
        action, condition = required[statement["Sid"]]
        if (statement.get("Effect") != "Allow" or statement.get("Principal") not in ("*", {"AWS": "*"})
                or statement.get("Action") != action or statement.get("Condition") != condition
                or statement.get("Resource") != full["Configuration"]["FunctionArn"]):
            raise ValueError("Unexpected gateway public permission")
    return fingerprint({"table_tags": sorted(table_tags, key=lambda t: t["Key"]),
                        "throughput": table["OnDemandThroughput"], "ttl_attribute": ttl["AttributeName"],
                        "url": {k: url.get(k) for k in ("FunctionUrl", "AuthType", "InvokeMode", "Cors")},
                        "public_policy": policy, "log_tags": log_tags})


def download_backup(location):
    url = urlsplit(location)
    if url.scheme != "https" or not url.hostname or not url.hostname.endswith(".amazonaws.com") or url.username or url.password:
        raise ValueError("Unexpected Lambda package download host")
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            raise ValueError("Unexpected package download redirect")
    with urllib.request.build_opener(NoRedirect).open(location, timeout=60) as response:
        data = response.read(MAX_ZIP + 1)
    if len(data) > MAX_ZIP:
        raise ValueError("Rollback package exceeds direct upload limit; Owner procedure required")
    return data


def release(code, manifest, mode, backup_dir=None, expected_sha=None, session=None, downloader=download_backup):
    if SPEC["function"] == "short-alpha-agent":
        raise ValueError("BLOCKED_FOR_DEPLOY: this draft forbids Short Alpha cloud check/apply until a separately reviewed Linux/parity implementation")
    if not code or len(code) > MAX_ZIP:
        raise ValueError("Invalid deployment package size")
    code_sha = digest(code)
    if mode == "apply" and (not backup_dir or expected_sha != code_sha):
        raise ValueError("Apply requires a fresh backup directory and the reviewed package SHA-256")
    session = session or boto3.Session(profile_name="default", region_name=REGION)
    caller = client(session, "sts").get_caller_identity()
    if caller.get("Account") != ACCOUNT or caller.get("Arn") != CALLER:
        raise ValueError("Wrong identity; no credential fallback")
    full, before = inspect_target(session)
    cfg = full["Configuration"]
    if manifest and (cfg["Architectures"] != [manifest["architecture"]]
                     or base64.b64decode(cfg["CodeSha256"]).hex() != manifest["live_baseline_sha256"]):
        raise ValueError("Short Alpha live baseline no longer matches the verified manifest")
    lam = client(session, "lambda")
    request = {"FunctionName": SPEC["function"], "ZipFile": code, "RevisionId": cfg["RevisionId"],
               "Publish": False, "DryRun": mode != "apply"}
    receipt = {"function": SPEC["function"], "account": ACCOUNT, "region": REGION, "mode": mode,
               "new_code_sha256": code_sha, "previous_code_sha256": cfg["CodeSha256"],
               "previous_revision": cfg["RevisionId"], "before": before}
    if mode != "apply":
        lam.update_function_code(**request)
        return {**receipt, "status": "permission_dry_run_only"}
    if backup_dir.exists():
        raise ValueError("Backup directory must be new; never overwrite recovery evidence")
    backup = downloader(full["Code"]["Location"])
    if base64.b64encode(hashlib.sha256(backup).digest()).decode() != cfg["CodeSha256"]:
        raise ValueError("Rollback package hash mismatch")
    backup_dir.mkdir(parents=True, exist_ok=False)
    (backup_dir / "previous.zip").write_bytes(backup)
    receipt["backup_sha256"] = digest(backup)
    receipt["status"] = "prepared"
    receipt_path = backup_dir / "release.json"
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    latest_full, latest_details = inspect_target(session)
    latest = latest_full["Configuration"]
    if latest["RevisionId"] != cfg["RevisionId"] or latest_details != before:
        raise ValueError("Function changed during preparation; no write attempted")
    receipt["status"] = "update_requested_outcome_unknown"
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    lam.update_function_code(**request)
    lam.get_waiter("function_updated_v2").wait(FunctionName=SPEC["function"], WaiterConfig={"Delay": 2, "MaxAttempts": 60})
    after_full, after = inspect_target(session)
    updated = after_full["Configuration"]
    expected = base64.b64encode(hashlib.sha256(code).digest()).decode()
    if updated["CodeSha256"] != expected or before != after:
        raise ValueError("Deployment state mismatch; inspect receipt, do not auto-retry or auto-rollback")
    receipt.update(status="code_verified_application_observation_pending", revision=updated["RevisionId"])
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("package", "check", "apply"), default="package")
    parser.add_argument("--output-zip", type=Path)
    parser.add_argument("--backup-dir", type=Path)
    parser.add_argument("--expected-code-sha256")
    parser.add_argument("--artifact", type=Path)
    parser.add_argument("--release-manifest", type=Path)
    args = parser.parse_args()
    try:
        code, manifest = package(ROOT, args.artifact, args.release_manifest)
        if args.output_zip:
            with args.output_zip.open("xb") as handle:
                handle.write(code)
        if args.mode == "package":
            print(json.dumps({"mode": "offline_package", "function": SPEC["function"], "sha256": digest(code),
                              "bytes": len(code), "members_are_explicit": True}))
            return 0
        print(json.dumps(release(code, manifest, args.mode, args.backup_dir, args.expected_code_sha256)))
        return 0
    except ClientError as error:
        print(json.dumps({"status": "stopped", "aws_error_code": error.response["Error"]["Code"],
                          "operation": error.operation_name, "automatic_escalation": False}))
        return 2
    except Exception as error:
        # Do not print raw SDK responses, signed download URLs or environment values.
        print(json.dumps({"status": "stopped", "reason": str(error) if isinstance(error, ValueError) else type(error).__name__,
                          "automatic_escalation": False}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
