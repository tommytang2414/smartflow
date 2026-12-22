"""Read a verified SmartFlow research archive without modifying research state.

An optional listing file is analyst-reviewed retrospective evidence. It can
resolve a historical purchase cohort, never alter an approved run or live alias.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from smartflow.research.common import canonical, digest, file_hash, read_json, utc
from smartflow.research.evidence import eligibility
from smartflow.research.insider import derive


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def save(path, data):
    """Reports and paper enrollments must not silently change on a rerun."""
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = data.encode() if isinstance(data, str) else canonical(data) + b"\n"
    if path.exists():
        require(path.read_bytes() == raw, "use_new_output_directory:" + path.name)
    else:
        with path.open("xb") as f:
            f.write(raw)


def write_csv(path, rows):
    if not rows:
        return
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    save(path, buf.getvalue())


def archived_reports(archive, conn):
    files = json.loads(archive.read("backup-manifest.json"))["files"]
    db_key = "state/research.sqlite3"
    data = archive.read(db_key)
    require(digest(data) == files[db_key], "research_database_hash")
    conn.deserialize(data)
    conn.execute("PRAGMA query_only=ON")
    conn.execute("PRAGMA trusted_schema=OFF")
    conn.row_factory = sqlite3.Row
    for row in conn.execute("SELECT * FROM runs WHERE status='approved' ORDER BY completed_at,id"):
        prefix = "state/" + row["directory"] + "/"
        manifest = archive.read(prefix + "manifest.json")
        require(digest(manifest) == row["manifest_hash"], "manifest_hash")
        mf = json.loads(manifest)
        require(mf["run_id"] == row["id"], "wrong_run")
        for name, sha in mf["files"].items():
            require(digest(archive.read(prefix + name)) == sha, "artifact_hash:" + name)
        for name, field in (("PACK.json", "pack_hash"), ("REPORT.md", "report_hash"),
                            ("ANALYSIS.json", "analysis_hash"), ("REVIEW.json", "review_hash")):
            require(mf["files"][name] == row[field], "unbound_file:" + name)
        review = json.loads(archive.read(prefix + "REVIEW.json"))
        require(review["verdict"] == "PASS_WITH_LIMITATIONS" and
                all(review[k + "_sha256"] == row[k + "_hash"] for k in ("report", "analysis", "pack")),
                "review_binding")
        pack = json.loads(archive.read(prefix + "PACK.json"))
        require(utc(pack["as_of"]) <= utc(row["completed_at"]), "future_packet")
        yield row, pack


def verify_purchase(conn, sec, item, listing, cutoff, ticker, *, use_xml_name=False):
    record = conn.execute("SELECT * FROM evidence WHERE id=?", (item["id"],)).fetchone()
    require(record is not None, "missing_event")
    body = json.loads(record["body"])
    require(digest(canonical(body)) == record["fingerprint"] and not eligibility(body, cutoff)
            and utc(record["imported_at"]) <= cutoff, "invalid_point_in_time_event")
    require(body["source"] == "sec_form4" and body["ticker"] == ticker
            and body["security_id"] == listing["cik"]
            and body["attributes"]["security_title"] == listing["title"]
            and body["action"] == "purchase" and body["raw_hash"] == item["raw_hash"]
            and item["source_current_eligible"] and body["source_url"] == item["source_url"],
            "purchase_class_or_source:" + ticker)
    row = sec.execute("SELECT payload,payload_sha256,retrieved_at FROM raw_events "
                      "WHERE source='sec_form4' AND source_event_id=?", (body["raw_identity"],)).fetchone()
    require(row and row[1] == body["raw_hash"] and utc(row[2]) <= cutoff, "late_or_missing_raw")
    payload = json.loads(row[0])
    require(digest(canonical(payload)) == row[1], "raw_hash")
    xml = payload["xml"]
    proof = derive(body, xml)
    require(proof["status"] == "MATCHED", "unmatched_xml")
    issuer = ElementTree.fromstring(xml).find(".//{*}issuer")
    require(issuer is not None and issuer.findtext("{*}issuerTradingSymbol") == ticker
            and issuer.findtext("{*}issuerName") and
            (use_xml_name or issuer.findtext("{*}issuerName") == listing["name"]),
            "raw_listing:" + ticker)
    return {**({"issuer": issuer.findtext("{*}issuerName")} if use_xml_name else {}),
            "id": item["id"], "raw_sha256": row[1], "transaction": proof["accepted_transaction_index"],
            "event": body["event_at"], "observed": body["observed_at"], "imported": record["imported_at"],
            "form4": body["source_url"]}


def extract(archive_path, sec_path=None, listings=None):
    """Historical selection always starts with the report as it actually appeared."""
    records, proofs, runs = [], {}, []
    listings = listings or {}
    with ZipFile(archive_path) as archive, closing(sqlite3.connect(":memory:")) as conn, \
            closing(sqlite3.connect(sec_path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
                    if sec_path else sqlite3.connect(":memory:")) as sec:
        sec.execute("PRAGMA query_only=ON")
        sec.execute("PRAGMA trusted_schema=OFF")
        if sec_path:
            require(sec_path.stem == "sec-" + file_hash(sec_path), "sec_snapshot_hash")
        for run, pack in archived_reports(archive, conn):
            runs.append({"id": run["id"], "approved": run["completed_at"],
                         "report_sha256": run["report_hash"], "pack_sha256": run["pack_hash"]})
            for d in pack["dossiers"]:
                ticker, tag = d["ticker"], d["stance"]
                known = d["identity_resolved"]
                code = "NO_LONG"
                if tag == "ACCUMULATION":
                    if known:
                        code = "AS_REPORTED" if d.get("instrument_type", "COMMON_STOCK") == "COMMON_STOCK" else "CONTEXT_ONLY"
                    elif ticker in listings:
                        listing = listings[ticker]
                        current = [e for e in d["evidence"] if e["current_window"]]
                        require(current and d["purchase_sources"] == ["sec_form4"] and not d["sale_sources"],
                                "mixed_or_missing_purchase")
                        checked = [verify_purchase(conn, sec, e, listing, utc(pack["as_of"]), ticker)
                                   for e in current if e["action"] == "purchase"]
                        require(checked, "purchase_proof_missing")
                        code = listing["kind"]
                        if code == "COMMON_STOCK":
                            require(len(checked) == d["current_evidence_count"] and
                                    listing["exchange"] in {"NYSE", "NASDAQ"} and
                                    listing["listing"].startswith("https://www.sec.gov/Archives/edgar/data/" +
                                                                  listing["cik"].lstrip("0") + "/"),
                                    "incomplete_or_unverified_listing")
                            code = "RECONSTRUCTED"
                        proofs[run["id"] + "/" + ticker] = dict(listing, rows=checked, classification=code)
                    else:
                        code = "UNRESOLVED"
                records.append({"id": run["id"], "approved": run["completed_at"], "ticker": ticker,
                                "security_key": d["security_key"], "resolved_then": known, "tag": tag,
                                "new": d["new_evidence_count"], "bootstrap": pack["bootstrap"],
                                "class": code, "sha256": run["report_hash"]})
        status = [dict(o) for o in conn.execute("SELECT status,count(*) AS n FROM runs GROUP BY status")]
    return {"archive": archive_path.name, "sec": sec_path.name if sec_path else None,
            "run_status": status, "runs": runs, "checks": proofs, "signals": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--sec", type=Path)
    parser.add_argument("--listings", type=Path)
    args = parser.parse_args()
    require(bool(args.sec) == bool(args.listings), "provide_paired_identity_inputs")
    data = extract(args.archive, args.sec, read_json(args.listings) if args.listings else {})
    save(args.out / "evidence.json", data)
    write_csv(args.out / "signals.csv", data["signals"])
    print("Verified reports", len(data["runs"]), "dossiers", len(data["signals"]),
          "XML rows", sum(len(p["rows"]) for p in data["checks"].values()))


if __name__ == "__main__":
    main()
