"""Single-user Windows paper journal. No broker, model, gateway job or mail invocation."""
from __future__ import annotations

import json
import re
import sqlite3
import urllib.error
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zipfile import ZipFile

from ops.paper_identity import listing, purchase_proof
from ops.paper_prices import Basic, key_for
from ops.paper_study import RULE, TARGET, cutoff, mark, metrics, report, reserve, sessions
from ops.review_signals import archived_reports, require, save
from smartflow.research.common import canonical, digest, file_hash, read_json, stamp, utc, write_json
from smartflow.research.company import SECReader
from smartflow.research.prices import NY

BASELINE = "paper-20261222T172906Z.json"
BASELINE_SHA = "666efa51de506dbbba9d542095f221fc5ff19cb2d139ebfe74aa91e44320513b"
ENROLLMENT_SHA = "dc2e78df73e784e2cb585d444e5246630397d6a7dff0f1e2623dda7b45bd8fc6"


def clock():
    return datetime.now(timezone.utc)


def reason(error):
    # Never log response bodies, URLs, headers, credentials or exception text.
    if type(error) is ValueError and re.fullmatch("[a-z_0-9]{2,64}", str(error)):
        return str(error)
    return type(error).__name__


def resume(root):
    enrollment = root / "enrollment.json"
    base = root / BASELINE
    require(file_hash(enrollment) == ENROLLMENT_SHA and file_hash(base) == BASELINE_SHA,
            "enrollment_changed")
    initial = read_json(base)
    require(initial["enrollment_sha256"] == digest(canonical(read_json(enrollment))), "enrollment_mismatch")
    directory = root / "auto" / "runs"
    directory.mkdir(parents=True, exist_ok=True)
    previous = BASELINE_SHA
    latest = {"history": initial["history"], "number": 0, "started": read_json(enrollment)["start"],
              "pairs": [], "decisions": {}, "rule": RULE}
    # Digest-named receipts form an append-only journal. Ignore incomplete temporary files.
    for i, path in enumerate(sorted(directory.glob("*.json")), 1):
        raw = path.read_bytes()
        hashed = digest(raw)
        require(path.name == f"{i:05d}-{hashed}.json", "journal_hash_or_gap")
        data = json.loads(raw)
        require(data["number"] == i and data["previous"] == previous and data["rule"] == RULE
                and data["started"] == latest["started"], "history_or_rule_changed")
        previous, latest = hashed, data
    latest["previous"] = previous
    return latest


def check_archive(gateway, now):
    receipt = read_json(gateway / "last-drain.json")
    archive = Path(receipt["archive"])
    require(receipt["status"] == "restore_verified" and
            archive.resolve().parent == (gateway / "backups").resolve() and
            re.fullmatch(r"state-\d{8}T\d{6}Z-[0-9a-f]{8}\.zip", archive.name) and
            utc(receipt["verified_at"]) <= now and
            read_json(archive.with_name(archive.name + ".receipt.json")) == receipt and
            file_hash(archive) == receipt["sha256"], "unverified_archive")
    created = datetime.strptime(archive.name[6:22], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    require(timedelta() <= now-created <= timedelta(hours=36), "stale_research_backup")
    return archive, receipt


def check_access(provider, proof, now):
    require(provider is not None, "awaiting_basic_setup")
    start = (now.astimezone(NY).date() - timedelta(days=12)).isoformat()
    spy = provider.get("SPY", "NYSE Arca", start, now)
    stock = provider.get(proof["ticker"], proof["exchange"], start, now)
    last = max(spy["rows"])
    require(last in stock["rows"] and float(stock["rows"][last]["volume"]) > 0,
            "missing_recent_session")
    return {"through": last, "stock": stock["source_sha256"], "spy": spy["source_sha256"]}


def scan(root, state, gateway, now, provider=None):
    archive_path, receipt = check_archive(gateway, now)
    reader = SECReader("tommytang.cc@gmail.com")
    pending = []
    history = []
    with ZipFile(archive_path) as archive, closing(sqlite3.connect(":memory:")) as db:
        for run, pack in archived_reports(archive, db):
            history.append({"id": run["id"], "report": run["report_hash"]})
            require(utc(run["completed_at"]) <= now, "future_approval")
            if utc(run["completed_at"]) <= utc(state["started"]):
                continue
            for d in pack["dossiers"]:
                if d["stance"] != "ACCUMULATION":
                    continue
                key = run["id"] + "/" + d["security_key"]
                if state["decisions"].get(key, {}).get("final"):
                    continue
                pending.append((key, run, pack, d))
        require(history[:len(state["history"])] == state["history"] and len(history) == receipt["approved_runs"],
                "changed_approved_history")
        state.update(history=history, archive=archive_path.name, archive_sha256=receipt["sha256"])
        for key, run, pack, d in sorted(pending, key=lambda entry: (entry[1]["completed_at"],
                                                                  entry[1]["id"], entry[3]["ticker"], entry[0])):
            signal = {"run": run["id"], "approved": run["completed_at"], "ticker": d["ticker"],
                      "original_identity": d["security_key"], "report_sha256": run["report_hash"],
                      "pack_sha256": run["pack_hash"]}
            windows = sessions(signal["approved"])
            decision = {**signal, "checked": stamp(), "final": False, "status": "pending_verification"}
            state["decisions"][key] = decision
            if clock() >= cutoff(windows):
                decision.update(final=True, status="missed_first_open")
                continue
            try:
                proof = purchase_proof(archive, db, pack, d)
                proof = listing(reader, proof, clock(), root / "proofs")
                proof.update(checked_at=stamp(), original=signal)
                proof_hash = digest(canonical(proof))
                save(root / "proofs" / (proof_hash + ".proof.json"), proof)
                decision["identity_sha256"] = proof_hash
                try:
                    checked = check_access(provider, proof, clock())
                except Exception as exc:
                    decision.update(final=False, status=reason(exc))
                    if provider and reason(exc) != "awaiting_basic_setup":
                        state["errors"].append("preflight/" + reason(exc))
                    if reason(exc) in {"provider_http_429", "provider_http_401", "provider_http_403"}:
                        break
                    continue
                reserve(state["pairs"], {**signal, "identity_sha256": proof_hash,
                                         "preflight": checked}, proof, clock())
                decision.update(final=True, status="paired_reservation")
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                decision.update(final=False, status="sec_unavailable_" + reason(exc))
                if getattr(exc, "code", None) in (403, 429):
                    state["errors"].append("sec_throttled")
                    break
            except ValueError as exc:
                decision.update(status=reason(exc), final=reason(exc) not in {
                    "cash_reserved_or_exhausted", "JSONDecodeError", "UnicodeDecodeError"})
            except (KeyError, IndexError, TypeError, sqlite3.Error, StopIteration) as exc:
                decision.update(final=False, status="evidence_unavailable_" + reason(exc))
                state["errors"].append("identity/" + reason(exc))
            if len(state["pairs"]) == TARGET:
                break


def mark_due(pairs, provider, now, errors):
    today = now.astimezone(NY).date().isoformat()
    due = [(p, leg) for p in pairs for leg in p["legs"].values()
           if "stock" not in leg and leg["days"][len(leg["marks"])] < today]
    if not due:
        return
    start = min(leg["days"][0] for p, leg in due)
    spy = provider.get("SPY", "NYSE Arca", start, now)
    series = {}
    for pair, leg in due:
        key = pair["security_key"]
        if key not in series:
            try:
                series[key] = provider.get(pair["ticker"], pair["exchange"], start, now)
            except ValueError as exc:
                if reason(exc) in {"provider_http_429", "provider_http_401", "provider_http_403"}:
                    raise
                errors.append(pair["ticker"] + "/" + reason(exc))
                series[key] = None
        if series[key]:
            try:
                mark(leg, series[key], spy, today)
            except ValueError as exc:
                errors.append(pair["ticker"] + "/" + reason(exc))


def tick(root, gateway, release):
    state = resume(root)
    if len(state["pairs"]) == TARGET and metrics(state["pairs"])["comparison"]:
        return publish(root, state)
    state.update(number=state["number"] + 1, release=release, errors=[], observed=stamp(),
                 quotes="AWAITING_BASIC_SETUP", quote_requests=0)
    provider = None
    try:
        key = key_for(root)
        if key:
            state["quotes"] = "BASIC_VERIFIED_AT_SETUP"
            provider = Basic(key)
            mark_due(state["pairs"], provider, clock(), state["errors"])
            if provider.count:
                state["quotes"] = "PARTIAL" if state["errors"] else "VERIFIED_BARS"
    except Exception as exc:
        state["quotes"] = "PRICE_CHECK_REQUIRED"
        state["errors"].append("prices/" + reason(exc))
    if len(state["pairs"]) < TARGET:
        before = len(state["pairs"])
        try:
            scan(root, state, gateway, clock(),
                 None if state["quotes"] == "PRICE_CHECK_REQUIRED" else provider)
        except Exception as exc:
            state["errors"].append("research/" + reason(exc))
        # Do not publish a reservation made in memory if subsequent lookups ran
        # through its opening auction. Leave headroom for the atomic receipt write.
        for pair in state["pairs"][before:]:
            if clock() + timedelta(seconds=60) >= cutoff(sessions(pair["approved"])):
                state["pairs"].remove(pair)
                key = pair["run"] + "/" + pair["original_identity"]
                state["decisions"][key].update(final=True, status="missed_commit_cutoff")
    state["quote_requests"] = provider.count if provider else 0
    state["finished"] = stamp()
    state["summary"] = metrics(state["pairs"])
    raw = canonical(state) + b"\n"
    path = root / "auto" / "runs" / f"{state['number']:05d}-{digest(raw)}.json"
    require(not path.exists(), "duplicate_tick")
    write_json(path, state)
    require(file_hash(path) == digest(raw), "journal_readback")
    return publish(root, state)


def publish(root, state):
    status = {k: state.get(k) for k in ("number", "observed", "finished", "release", "archive",
                                      "quotes", "quote_requests", "summary", "errors")}
    status["approved_reports"] = len(state["history"])
    status["decisions"] = len(state["decisions"])
    status["identity_retry"] = sum(not v["final"] for v in state["decisions"].values())
    status["held"] = {k: v["status"] for k, v in state["decisions"].items()
                      if v["status"] != "paired_reservation"}
    status["stage"] = ("COMPLETE" if state["summary"]["comparison"] else
                       "NEEDS_ATTENTION" if state["errors"] or status["identity_retry"] else
                       "AWAITING_BASIC_SETUP" if state["quotes"] == "AWAITING_BASIC_SETUP" else
                       "TRACKING" if state["pairs"] else "AWAITING_SIGNAL")
    if state["summary"]["comparison"]:
        save(root / "auto" / "COMPARISON.md", report(state["summary"]))
    write_json(root / "auto" / "status.json", status)
    return status


def run(root, gateway, release):
    import msvcrt
    directory = root / "auto"
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "study.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            status = tick(root, gateway, release)
            write_json(directory / "heartbeat.json", {"observed": stamp(), "release": release,
                       "stage": status["stage"], "receipt": status["number"]})
            return 1 if status["errors"] else 0
        except Exception as exc:
            write_json(directory / "heartbeat.json", {"observed": stamp(), "release": release,
                       "stage": "STOPPED", "error": reason(exc)})
            return 2
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
