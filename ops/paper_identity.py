"""Point-in-time research evidence plus independent SEC listing proof for paper only."""
from __future__ import annotations

import json
import re
import sqlite3
from contextlib import closing
from datetime import date
from html.parser import HTMLParser

from ops.review_signals import require, save, verify_purchase
from smartflow.research.common import canonical, digest, utc
from smartflow.research.evidence import eligibility
from smartflow.research.prices import NY


def common_class(title):
    # Never infer "common" from an issuer or a ticker. Par value is not a class.
    text = " ".join(title.lower().split())
    text = re.sub(r"^\$(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+) (?:par value )?", "", text)
    text = re.sub(r",? (?:par value (?:of )?\$?[0-9.]+(?: per share)?|"
                  r"\$[0-9.]+ par value(?: per share)?|no par value)$", "", text)
    m = re.fullmatch(r"(?:class ([a-z]) )?common (?:stock|shares)", text)
    require(m is not None, "unsupported_share_title")
    return "CLASS_" + m[1].upper() if m[1] else "COMMON"


class Cover(HTMLParser):
    """Read DEI fields within a single inline XBRL context, never across classes."""
    def __init__(self):
        super().__init__()
        self.facts = {}
        self.field = None
        self.context = self.identifier = None
        self.entities = {}

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "xbrli:context":
            self.context = attr.get("id")
        if tag == "xbrli:identifier" and self.context and attr.get("scheme") in {
                "http://www.sec.gov/CIK", "https://www.sec.gov/CIK"}:
            self.identifier = []
        if tag != "ix:nonnumeric":
            return
        name = attr.get("name", "").lower()
        if name in {"dei:entitycentralindexkey", "dei:security12btitle",
                    "dei:tradingsymbol", "dei:securityexchangename"}:
            require(not self.field and attr.get("contextref") and not attr.get("continuedat"),
                    "ambiguous_cover")
            self.field = (attr["contextref"], name[4:])
            self.parts = []

    def handle_data(self, data):
        if self.identifier is not None:
            self.identifier.append(data)
        if self.field:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "xbrli:identifier" and self.identifier is not None:
            require(self.context not in self.entities, "duplicate_context_identifier")
            self.entities[self.context] = "".join(self.identifier).strip().zfill(10)
            self.identifier = None
        if tag == "xbrli:context":
            self.context = None
        if tag == "ix:nonnumeric" and self.field:
            ctx, name = self.field
            field = self.facts.setdefault(ctx, {})
            text = " ".join("".join(self.parts).split())
            require(field.get(name, text) == text, "conflicting_cover")
            field[name] = text
            self.field = None


def cover_proof(raw, cik, ticker, share_class, exchange):
    parser = Cover()
    parser.feed(raw.decode("utf-8"))
    parser.close()
    facts = list(parser.facts.values())
    require({x["entitycentralindexkey"].zfill(10) for x in facts if "entitycentralindexkey" in x}
            == {cik}, "cover_cik")
    rows = []
    for context, row in parser.facts.items():
        if row.get("tradingsymbol") != ticker:
            continue
        require(parser.entities.get(context) == cik, "cover_context_cik")
        title = row.get("security12btitle", "")
        if re.search(r"\b(notes|debentures|bonds)\b", title, re.I):
            continue
        require(common_class(title) == share_class, "cover_share_mismatch")
        rows.append(row)
    require(len(rows) == 1, "cover_share_mismatch")
    venue = rows[0].get("securityexchangename", "").upper()
    patterns = {"NYSE": r"(?:THE )?(?:NEW YORK STOCK EXCHANGE|NYSE)(?: LLC)?",
                "NASDAQ": r"(?:THE )?NASDAQ(?: (?:STOCK|GLOBAL SELECT|GLOBAL|CAPITAL) MARKET)?(?: LLC)?"}
    require(re.fullmatch(patterns[exchange], venue), "cover_exchange")
    return rows[0]


def listing(reader, proof, now, directory):
    cik, ticker = proof["cik"], proof["ticker"]
    require(re.fullmatch(r"[0-9]{10}", cik) and re.fullmatch("[A-Z]{1,6}", ticker),
            "listing_input")
    url = "https://data.sec.gov/submissions/CIK" + cik + ".json"
    raw = reader.get(url)
    s = json.loads(raw)
    require(str(s["cik"]).zfill(10) == cik and s.get("entityType") == "operating"
            and s["tickers"].count(ticker) == 1 and len(s["tickers"]) == len(s["exchanges"]),
            "issuer_or_listing")
    exchange = s["exchanges"][s["tickers"].index(ticker)].upper()
    require(exchange in {"NYSE", "NASDAQ"}, "unsupported_exchange")
    recent = s["filings"]["recent"]
    index = next((i for i, f in enumerate(recent["form"]) if f in ("10-Q", "10-K")), None)
    require(index is not None, "no_domestic_periodic_filing")
    day = date.fromisoformat(recent["filingDate"][index])
    require(0 <= (now.astimezone(NY).date() - day).days <= 160 and
            utc(recent["acceptanceDateTime"][index]) <= now, "stale_or_future_periodic_filing")
    accession, doc = (recent[k][index] for k in ("accessionNumber", "primaryDocument"))
    require(re.fullmatch(r"\d{10}-\d{2}-\d{6}", accession) and
            re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*\.html?", doc, re.I), "filing_path")
    link = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{doc}"
    page = reader.get(link)
    row = cover_proof(page, cik, ticker, proof["class"], exchange)
    save(directory / (digest(raw) + ".json"), raw.decode("utf-8"))
    save(directory / (digest(page) + ".htm"), page.decode("utf-8"))
    return {**proof, "exchange": exchange, "submission_sha256": digest(raw), "submission": url,
            "cover": row, "filed": day.isoformat(), "filing": link, "filing_sha256": digest(page),
            "security_key": f"US:{cik}:{ticker}:" + proof["class"]}


def eligible_buy(pack, d):
    require(d["stance"] == "ACCUMULATION" and d["market"] == "US" and
            d["instrument_type"] in ("COMMON_STOCK", "UNRESOLVED") and not pack["bootstrap"]
            and not d["sale_sources"] and d["new_evidence_count"] > 0, "not_fresh_common_buy")
    rows = [e for e in d["evidence"] if e["current_window"]]
    require(len(rows) == d["current_evidence_count"] and
            len({e["id"] for e in rows}) == len(rows), "incomplete_packet")
    buys = [e for e in rows if e["action"] == "purchase"]
    allowed = {s["source"] for s in pack["source_assessments"] if s["eligible_for_current_research"]}
    require(any(e["new_since_approved_analysis"] for e in buys) and
            all(e["source_current_eligible"] and e["source"] in allowed & {"sec_form4", "congress"}
                for e in buys), "no_fresh_eligible_purchase")
    if not d["identity_resolved"]:
        require(d["purchase_sources"] == ["sec_form4"] and len(buys) == len(rows),
                "unresolved_non_sec")
    return buys


def purchase_proof(archive, db, pack, d):
    buys = eligible_buy(pack, d)
    cutoff, ticker = utc(pack["as_of"]), d["ticker"]
    require(re.fullmatch("[A-Z]{1,6}", ticker) and ticker != "SPY", "unsupported_symbol")
    identity = d.get("identity_proof") if d["identity_resolved"] else None
    classes, issuers, proofs = set(), set(), []
    if identity:
        require(identity["proof_ids"] and identity["sec_titles"], "missing_alias_proof")
        classes.update(common_class(t) for t in identity["sec_titles"])
        issuers.add(identity["issuer_cik"].zfill(10))
    sec_hash = None
    with closing(sqlite3.connect(":memory:")) as sec:
        for item in buys:
            row = db.execute("SELECT * FROM evidence WHERE id=?", (item["id"],)).fetchone()
            require(row is not None, "missing_purchase")
            body = json.loads(row["body"])
            require(digest(canonical(body)) == row["fingerprint"] and utc(row["imported_at"]) <= cutoff
                    and not eligibility(body, cutoff) and body["source"] == item["source"]
                    and body["raw_hash"] == item["raw_hash"] and body["action"] == "purchase"
                    and body["ticker"] == ticker, "event_mismatch")
            if item["source"] == "congress":
                require(identity and d["instrument_type"] == "COMMON_STOCK", "unresolved_house")
                proofs.append({"id": item["id"], "raw_sha256": body["raw_hash"],
                               "approved_proof_ids": identity["proof_ids"]})
                continue
            attrs = body["attributes"]
            require(body["side"] == "BUY" and attrs["transaction_code"] == "P"
                    and attrs["instrument_type"] == "non_derivative" and attrs["acquired_disposed"] == "A"
                    and body["security_id"] == item["issuer_cik"], "invalid_form4_buy")
            title, cik = attrs["security_title"], body["security_id"]
            classes.add(common_class(title))
            issuers.add(cik.zfill(10))
            if sec_hash is None:
                sec_hash = next(s["snapshot_hash"] for s in pack["source_assessments"]
                                if s["source"] == "sec_form4" and s["eligible_for_current_research"])
                require(re.fullmatch("[a-f0-9]{64}", sec_hash), "invalid_sec_snapshot")
                source_path = "state/snapshots/" + sec_hash + ".db"
                source = archive.read(source_path)
                require(digest(source) == sec_hash, "sec_snapshot_hash")
                # deserialize cannot open a WAL in memory. Accept only a checkpointed
                # standalone image and change the in-memory journal mode bytes only.
                require(source_path + "-wal" not in archive.namelist() or
                        archive.getinfo(source_path + "-wal").file_size == 0, "unapplied_wal")
                if source[18:20] == bytes([2, 2]):
                    source = source[:18] + bytes([1, 1]) + source[20:]
                sec.deserialize(source)
                del source
                sec.execute("PRAGMA query_only=ON")
                sec.execute("PRAGMA trusted_schema=OFF")
            proofs.append(verify_purchase(db, sec, item, {"cik": cik, "title": title},
                                          cutoff, ticker, use_xml_name=True))
    require(len(issuers) == len(classes) == 1, "conflicting_purchase_class")
    return {"ticker": ticker, "cik": issuers.pop(), "class": classes.pop(), "rows": proofs,
            "new_ids": sorted(e["id"] for e in buys if e["new_since_approved_analysis"]),
            "snapshot_sha256": sec_hash}
