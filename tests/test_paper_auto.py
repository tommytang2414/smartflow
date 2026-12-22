"""No account, orders, provider, scheduler or production state needed."""
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from ops import paper_auto as auto
from ops.paper_identity import common_class, cover_proof, eligible_buy
from ops.paper_prices import Basic, checked_series, dpapi
from ops.paper_study import DAYS, RULE, TARGET, cashflow, cutoff, mark, metrics, report, reserve, sessions
from smartflow.research.common import canonical, digest, read_json, utc

NOW = utc("2026-12-24T10:00:00Z")
SIGNAL = {"run": "approved", "approved": "2026-12-24T03:10:00Z", "ticker": "ONE"}
PROOF = {"security_key": "US:0000000123:ONE:COMMON", "exchange": "NASDAQ", "ticker": "ONE",
         "new_ids": ["fresh"]}


def bars(n=1, k=100):
    return {"rows": {d: {"open": str(k), "close": str(k + n), "volume": "7"} for d in DAYS},
            "source_sha256": "a" * 64}


def meta():
    return {"status": "ok", "meta": {"type": "Common Stock", "symbol": "ONE", "exchange": "NASDAQ",
            "mic_code": "XNGS", "interval": "1day", "exchange_timezone": "America/New_York",
            "currency": "USD"}, "values": [{"datetime": "2026-12-23", "volume": "12",
            "open": "5", "close": "6", "high": "6", "low": "5"}]}


def filing(cik="123", extra=""):
    def field(ctx, key, text):
        return f'<ix:nonNumeric contextRef="{ctx}" name="dei:{key}"><span>{text}</span></ix:nonNumeric>'
    result = field("a", "EntityCentralIndexKey", "123")
    for ctx, title in [("a", "Common Stock, $0.05 Par Value Per Share"), ("b", extra)]:
        if title:
            result += (f'<xbrli:context id="{ctx}"><xbrli:entity>'
                       f'<xbrli:identifier scheme="http://www.sec.gov/CIK">{cik}</xbrli:identifier>'
                       '</xbrli:entity></xbrli:context>')
            result += field(ctx, "TradingSymbol", "ONE") + field(ctx, "Security12bTitle", title)
            result += field(ctx, "SecurityExchangeName", "NASDAQ Global Market")
    return result.encode()


class TestFeed(unittest.TestCase):
    def test_exclusive_end_at_new_york_midnight_with_header_auth(self):
        from urllib.parse import parse_qs, urlparse
        with patch("ops.paper_prices.urllib.request.build_opener") as factory:
            opener = factory.return_value
            opener.open.return_value.__enter__.return_value.read.return_value = canonical(meta())
            now = utc("2026-12-25T01:00:00Z")  # still 24 December in New York
            checked = Basic("test-key-no-account").get("ONE", "NASDAQ", "2026-12-23", now)
            req = opener.open.call_args.args[0]
            self.assertEqual(parse_qs(urlparse(req.full_url).query)["end_date"], ["2026-12-24"])
            self.assertNotIn("test-key", req.full_url)
            self.assertEqual(req.get_header("Authorization"), "apikey test-key-no-account")
            self.assertIn("2026-12-23", checked["rows"])

    def test_cross_asset_and_class_proof(self):
        self.assertEqual(common_class("$.05 Common Stock"), "COMMON")
        self.assertEqual(common_class("Class A Common Stock"), "CLASS_A")
        for bad in ("Class A ADR", "Common Shares (2330.TW)", "Common Stock Warrants", "JCTC"):
            with self.assertRaises(ValueError):
                common_class(bad)
        cover_proof(filing(extra="3% Notes due 2030"), "0000000123", "ONE", "COMMON", "NASDAQ")
        for document in (filing(cik="124"), filing(extra="Common Stock"), filing(extra="Class A Common Stock")):
            with self.assertRaises(ValueError):
                cover_proof(document, "0000000123", "ONE", "COMMON", "NASDAQ")
        with self.assertRaises(ValueError):
            cover_proof(filing(), "0000000123", "ONE", "CLASS_A", "NASDAQ")

    def test_fresh_context_does_not_make_an_old_purchase_fresh(self):
        pack = {"bootstrap": False, "source_assessments": [{"source": "sec_form4",
                                                           "eligible_for_current_research": True}]}
        d = {"stance": "ACCUMULATION", "instrument_type": "UNRESOLVED", "market": "US", "sale_sources": [],
             "purchase_sources": ["sec_form4"], "new_evidence_count": 1, "identity_resolved": False,
             "current_evidence_count": 1, "evidence": [{"id": "E", "source": "sec_form4", "current_window": True,
                "action": "purchase", "source_current_eligible": True, "new_since_approved_analysis": False}]}
        with self.assertRaises(ValueError):
            eligible_buy(pack, d)
        d["evidence"][0]["new_since_approved_analysis"] = True
        self.assertEqual(len(eligible_buy(pack, d)), 1)
        d["current_evidence_count"] = 2
        with self.assertRaises(ValueError):
            eligible_buy(pack, d)

    def test_no_access_without_provider(self):
        with self.assertRaisesRegex(ValueError, "awaiting_basic_setup"):
            auto.check_access(None, PROOF, NOW)

    def test_provider_venue_currency_type_and_closed_sessions(self):
        a = checked_series(canonical(meta()), "ONE", "NASDAQ", NOW)
        self.assertIn("2026-12-23", a["rows"])
        for field, value in (("mic_code", "OCEA"), ("symbol", "ONEA"), ("type", "ETF"), ("currency", "CAD")):
            raw = meta()
            raw["meta"][field] = value
            with self.assertRaises(ValueError):
                checked_series(canonical(raw), "ONE", "NASDAQ", NOW)
        etf = meta()
        etf["meta"].update(symbol="SPY", type="ETF", mic_code="ARCX", exchange="NYSE")
        checked_series(canonical(etf), "SPY", "NYSE Arca", NOW)
        etf["meta"].update(mic_code="OCEA")
        with self.assertRaises(ValueError):
            checked_series(canonical(etf), "SPY", "NYSE Arca", NOW)
        with self.assertRaises(ValueError):
            checked_series(canonical(meta()), "ONE", "NASDAQ", NOW - timedelta(days=1))

    @unittest.skipUnless(os.name == "nt", "Windows DPAPI")
    def test_user_bound_secret_storage_with_synthetic_bytes(self):
        value = os.urandom(24)
        sealed = dpapi(value, True)
        self.assertNotEqual(sealed, value)
        self.assertEqual(dpapi(sealed, False), value)


class TestPairs(unittest.TestCase):
    def test_dates_funding_and_no_retroactive_selection(self):
        pairs = []
        reserve(pairs, SIGNAL, PROOF, NOW)
        a, b = pairs[0]["legs"].values()
        self.assertEqual((a["days"][0], b["days"][0]), ("2026-12-24", "2026-12-28"))
        self.assertEqual((a["days"][-1], b["days"][-1]), ("2026-12-31", "2027-01-04"))
        with self.assertRaisesRegex(ValueError, "repeat_evidence"):
            reserve(pairs, SIGNAL, PROOF, NOW)
        with self.assertRaisesRegex(ValueError, "overlap"):
            reserve(pairs, SIGNAL, dict(PROOF, new_ids=["fresh2"]), NOW)
        with self.assertRaisesRegex(ValueError, "missed_first_open"):
            reserve([], SIGNAL, PROOF, cutoff(sessions(SIGNAL["approved"])))
        for i in range(1, 10):
            reserve(pairs, SIGNAL, dict(PROOF, ticker=str(i), new_ids=[str(i)]), NOW)
        with self.assertRaisesRegex(ValueError, "cash_reserved"):
            reserve(pairs, SIGNAL, dict(PROOF, ticker="ZZZ", new_ids=["extra"]), NOW)

    def test_incomplete_bars_do_not_make_zero_returns(self):
        pairs = []
        reserve(pairs, SIGNAL, PROOF, NOW)
        stock = bars()
        leg = pairs[0]["legs"]["next_session"]
        del stock["rows"][leg["days"][2]]
        with self.assertRaisesRegex(ValueError, "awaiting_matched_bar"):
            mark(leg, stock, bars(0), "2027-01-06")
        self.assertEqual(len(leg["marks"]), 2)
        with self.assertRaisesRegex(ValueError, "provider_revision"):
            mark(leg, bars(2), bars(0), "2027-01-06")
        self.assertEqual(metrics(pairs)["paired_closes"], 0)
        mark(leg, bars(), bars(0), "2027-01-06")
        self.assertEqual(metrics(pairs)["paired_closes"], 0)
        self.assertAlmostEqual(leg["stock"]["net"], 1000 * (1.01 * .999 / 1.001 - 1))
        self.assertAlmostEqual(leg["spy"]["net"], cashflow(1)["net"])

    def test_30_pairs_not_30_legs_and_freeze(self):
        pairs = []
        stock, spy = bars(2), bars(0)
        for i in range(TARGET):
            day = DAYS[1 + i*7]
            decision = utc(day + "T18:00:00Z")
            reserve(pairs, dict(SIGNAL, approved=decision.isoformat(), run=str(i)),
                    dict(PROOF, new_ids=[str(i)]), decision)
            first, late = pairs[-1]["legs"].values()
            mark(first, stock, spy, DAYS[7+i*7])
            self.assertIsNone(metrics(pairs)["comparison"])
            mark(late, bars(1), spy, DAYS[8+i*7])
        m = metrics(pairs)
        self.assertEqual(m["paired_closes"], TARGET)
        self.assertEqual(m["comparison"]["delayed_wins"], 0)
        self.assertAlmostEqual(m["comparison"]["delayed_minus_normal"],
                               30*(cashflow(1.01)["net"] - cashflow(1.02)["net"]))
        self.assertIn("30 matched", report(m))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sample = {"pairs": pairs, "history": [], "summary": m, "errors": [], "decisions": {}}
            with patch.object(auto, "resume", return_value=sample), patch.object(auto, "key_for") as key:
                self.assertEqual(auto.tick(root, root, "v1")["stage"], "COMPLETE")
                self.assertEqual(auto.tick(root, root, "v1")["stage"], "COMPLETE")
                key.assert_not_called()
            self.assertEqual((root / "auto/COMPARISON.md").read_text(encoding="utf8"), report(m))
        with self.assertRaisesRegex(ValueError, "target_reserved"):
            reserve(pairs, SIGNAL, PROOF, NOW)

    def test_tick_recovery_and_unchanged_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "auto/runs").mkdir(parents=True)
            state = {"number": 0, "history": [], "pairs": [], "decisions": {}, "rule": RULE}
            with patch.object(auto, "resume", return_value=state), patch.object(auto, "scan",
                      side_effect=KeyError("secret-provider-message")):
                out = auto.tick(root, root, "v1")
                self.assertEqual(out["stage"], "NEEDS_ATTENTION")
                self.assertNotIn("secret-provider-message", json.dumps(out))
            path = next((root / "auto/runs").glob("*.json"))
            self.assertIn(digest(path.read_bytes()), path.name)
            self.assertEqual(read_json(path)["number"], 1)

    def test_normal_early_close_before_late_leg_and_idempotent(self):
        class Daily:
            count = 0

            def get(self, ticker, exchange, start, now):
                self.count += 1
                return bars(1 if ticker == "ONE" else 0)

        provider, pairs, errors = Daily(), [], []
        auto.check_access(provider, PROOF, NOW)
        reserve(pairs, SIGNAL, PROOF, NOW)
        auto.mark_due(pairs, provider, utc("2027-01-01T16:00:00Z"), errors)
        self.assertEqual(metrics(pairs)["paired_closes"], 0)
        self.assertEqual(metrics(pairs)["books"]["next_session"]["closed"], 1)
        auto.mark_due(pairs, provider, utc("2027-01-05T16:00:00Z"), errors)
        self.assertEqual(metrics(pairs)["paired_closes"], 1)
        auto.mark_due(pairs, provider, utc("2027-01-05T17:00:00Z"), errors)
        self.assertEqual(provider.count, 6)
        self.assertFalse(errors)

    def test_failure_in_identity_is_retryable(self):
        from unittest.mock import MagicMock
        state = {"history": [], "started": "2026-12-22T12:00:00Z", "pairs": [], "decisions": {}, "errors": []}
        run = {"id": "x", "report_hash": "a", "pack_hash": "b", "completed_at": SIGNAL["approved"]}
        pack = {"dossiers": [{"stance": "ACCUMULATION", "ticker": "ONE", "security_key": "unresolved"}]}
        with patch.object(auto, "check_archive", return_value=(Path("demo"), {"approved_runs": 1, "sha256": "abc"})), \
                patch.object(auto, "ZipFile", MagicMock()), patch.object(auto, "clock", return_value=NOW), \
                patch.object(auto, "archived_reports", return_value=[(run, pack)]), \
                patch.object(auto, "purchase_proof", side_effect=KeyError("missing_snapshot")):
            auto.scan(Path("."), state, Path("."), NOW)
        d = state["decisions"]["x/unresolved"]
        self.assertFalse(d["final"])
        self.assertIn("evidence_unavailable", d["status"])
