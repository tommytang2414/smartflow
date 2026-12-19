"""Offline regressions for bounded evidence and independent review."""
import copy
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from smartflow.research.__main__ import analyze
from smartflow.research.common import canonical, digest, file_hash, stamp, utc, write_json
from smartflow.research.followups import latest_results
from smartflow.research.model import render_report, validate_analysis
from smartflow.research.pack import build_pack, packet_rows


NOW = utc("2026-12-19T03:00:00Z")
F_ID = "F" + "a" * 24


def packet(new=9, old=0, reverse=False):
    rows = []
    for i in range(new + old + 8):
        recent = i < new + old
        observed = ("2026-12-17" if i < new else "2026-12-18") if recent else "2026-11-25"
        rows.append(dict(id=f"E{i:024x}", source="sec_form4", market="US", security_id="1",
                         ticker="FIXTURE", attributes={}, entities=[{"entity_cik": str(1 if recent else i)}],
                         observed_at=observed, event_at=observed, filed_at=observed, raw_identity=str(i),
                         research_first_imported_at="2026-12-18" if i < new else "2026-12-01",
                         action="sale" if recent else "purchase", execution_status="reported",
                         value="10", quantity="2", currency="USD", parser_version="fixture",
                         raw_hash="a" * 64, source_url="https://example.invalid"))
    if reverse:
        rows.reverse()
    state = dict(source="sec_form4", eligible_for_current_research=True, snapshot_gate="PASS",
                 snapshot_fresh=True, event_fresh=True, health_at_snapshot="healthy",
                 window_reliability="1", generated_at=stamp(NOW), raw_without_children=0)
    check = dict(id=F_ID, task_id="task", security_key="fixture", route="motivation", outcome="UNKNOWN", result_hash="a"*64,
                 semantic_hash="b"*64, limitation="Unresolved", checked=dict(full_current_stance="DISTRIBUTION",
                 current_evidence_ids=[], raw_checks=[], company_documents=[]))
    store = Mock()
    store.previous.return_value = None
    store.db.execute.side_effect = lambda sql, *args: Mock(fetchone=lambda: ("2026-12-10",)) if "completed_at" in sql else []
    with patch("smartflow.research.pack.select_events", return_value=(rows, {})), \
            patch("smartflow.research.pack.source_assessments", return_value=[state]), \
            patch("smartflow.research.pack.latest_results", return_value=[check]), \
            patch("smartflow.research.pack.security_key", return_value=("fixture", False)), \
            patch("smartflow.research.pack.enrich", return_value={}):
        return build_pack(store, [], as_of=NOW)


def analysis(pack):
    tx = pack["dossiers"][0]["evidence"][0]["id"]
    return dict(pack_sha256=digest(canonical(pack)), overview="研究摘要。", items=[dict(
        security_key="fixture", summary="限於所附披露。", change_since_previous="有新增交易。",
        claims=[dict(kind="OPEN_QUESTION", text="交易動機未明。", evidence_ids=[tx])],
        counterevidence_ids=[], questions=["交易動機有冇其他解釋？"],
        thesis=dict(status="WATCH", hypothesis="有出售披露。", support_ids=[tx],
                    counter_ids=[], invalidation_condition="披露更正。", next_evidence="原件。"))])


class PacketTests(unittest.TestCase):
    def test_diversity_and_no_duplicates_within_new_rows(self):
        rows = [dict(id=f"{i:02d}", source="sec_form4", action="purchase" if i == 17 else "sale",
                     observed_at="2026-12-18", entities=[{"entity_cik": str(i if i == 16 else 1)}])
                for i in range(18)]
        ids = {e["id"] for e in rows}
        chosen = packet_rows(rows, ids, ids)
        self.assertEqual(len({e["id"] for e in chosen}), 12)
        self.assertTrue({"16", "17"} <= {e["id"] for e in chosen})
        self.assertEqual(chosen, packet_rows(rows[::-1], ids, ids))

    def test_history_cannot_displace_new_rows(self):
        p = packet()
        d = p["dossiers"][0]
        self.assertEqual(sum(e["new_since_approved_analysis"] for e in d["evidence"]), 9)
        self.assertEqual(len(d["evidence"]), 12)
        self.assertEqual(d["stance"], "DISTRIBUTION")
        self.assertEqual(p, packet(reverse=True))

    def test_overflow_and_separate_windows(self):
        for new, old, included in [(18, 0, 12), (9, 7, 9), (0, 8, 0)]:
            with self.subTest(new=new):
                p = packet(new, old)
                d = p["dossiers"][0]
                cap = min(new + old, 12)
                self.assertEqual(len(d["evidence"]), 12)
                self.assertEqual(sum(e["current_window"] for e in d["evidence"]), cap)
                self.assertEqual(sum(e["new_since_approved_analysis"] for e in d["evidence"]), included)
                self.assertEqual(len(p["material_inputs"]["candidates"][0][3]), new + old)
                self.assertEqual(d["packet_coverage"]["new_omitted"], new - included)
                self.assertEqual(d["packet_coverage"]["current_omitted"], new + old - cap)
                for a in (None, analysis(p)):
                    report = render_report(p, a, status="fixture")
                    self.assertIn(f"本輪收錄 {cap}/{new+old} 筆", report)
                    self.assertIn(f"新增收錄 {included}/{new} 筆，未收錄 {new-included} 筆", report)
                    if cap < new + old:
                        self.assertIn("只可概括已收錄原件", report)

    def test_followups_owned_by_renderer(self):
        p = packet()
        a = analysis(p)
        validate_analysis(p, a)
        self.assertIn(F_ID + " / motivation：UNKNOWN", render_report(p, a, status="fixture"))
        for text in ("已執行嘅動機覆查仍屬未知，身份覆查亦只屬部分結果。", "Follow-up checks returned PARTIAL."):
            bad = copy.deepcopy(a)
            bad["items"][0]["claims"][0]["text"] = text
            with self.assertRaisesRegex(ValueError, "followup"):
                validate_analysis(p, bad)
        for key in ("claims", "thesis", "summary", "counterevidence_ids"):
            bad = copy.deepcopy(a)
            item = bad["items"][0]
            if key == "claims":
                item[key][0]["evidence_ids"].append(F_ID)
            elif key == "thesis":
                item[key]["support_ids"] = [F_ID]
            elif key == "summary":
                item[key] = "覆查只屬部分結果。"
            else:
                item[key] = [F_ID]
            with self.assertRaises(ValueError):
                validate_analysis(p, bad)

    def test_attempt_identity_and_outcome_match_sealed_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Mock(root=Path(tmp))
            body = dict(task_id="task", outcome="UNKNOWN", checked_security_key="fixture", route="motivation",
                        resolved=False, limitation="Unknown", source_gates=[], checked={"company_documents": []})
            ih = digest(canonical(body))
            fid = "F" + digest(canonical(["task", stamp(NOW), ih]))[:24]
            path = store.root / fid / "result.json"
            write_json(path, dict(body, input_hash=ih, cutoff=stamp(NOW), next_check_at=stamp(NOW)))
            row = dict(directory=fid, id=fid, result_hash=file_hash(path), input_hash=ih, cutoff=stamp(NOW),
                       task_id="task", outcome="UNKNOWN")
            store.db.execute.return_value = [row]
            self.assertEqual(latest_results(store, NOW)[0]["id"], fid)
            for change in (dict(outcome="PARTIAL"), dict(id=F_ID), dict(cutoff="2026-12-01")):
                store.db.execute.return_value = [{**row, **change}]
                with self.assertRaisesRegex(ValueError, "followup_result_binding"):
                    latest_results(store, NOW)

    def test_review_remains_mandatory_after_correction(self):
        p = packet()
        for fault in ("same_thread", "wrong_hash", "needs_revision"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                store = Mock(db=sqlite3.connect(":memory:"))
                self.addCleanup(store.db.close)
                store.db.execute("CREATE TABLE runs (id TEXT, status TEXT, completed_at TEXT)")
                store.db.execute("INSERT INTO runs VALUES ('run','prepared',NULL)")
                roles = []

                def fake_cli(executable, directory, role, payload, schema, **kwargs):
                    roles.append(role)
                    if role.startswith("analyst"):
                        a = analysis(p)
                        if role == "analyst-0":
                            a["items"][0]["claims"][0]["text"] = "動機覆查仍屬未知。"
                        else:
                            self.assertIn("followup", payload["correction"]["reason_code"])
                        return a, {"thread_id": "analyst"}
                    review = {k: payload[k] for k in ("pack_sha256", "analysis_sha256", "report_sha256")}
                    review.update(verdict="NEEDS_REVISION" if fault == "needs_revision" else "PASS_WITH_LIMITATIONS",
                                  limitations=["有限覆蓋。"], findings="已核對。")
                    if fault == "wrong_hash":
                        review["report_sha256"] = "0" * 64
                    return review, {"thread_id": "analyst" if fault == "same_thread" else "independent"}

                with patch("smartflow.research.__main__.run_model", fake_cli):
                    error = "independent_review_rejected" if fault == "needs_revision" else "independent_review_binding_invalid"
                    with self.assertRaisesRegex(ValueError, error):
                        analyze(store, Path("unused"), Path("unused"), NOW, None, prepared=(p, "run", Path(tmp)))
                self.assertEqual(roles, ["analyst-0", "analyst-1", "review-1"])
                self.assertEqual(store.db.execute("SELECT status FROM runs").fetchone()[0], "needs_attention")
                store.approve.assert_not_called()
                self.assertFalse((Path(tmp) / "REPORT.md").exists())
