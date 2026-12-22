import unittest
from datetime import datetime, timezone

from ops.signal_backtest import calendar, matched, pick, position, prices_checked, simulate
from ops.signal_paper import BOOKS, HOLIDAYS, POLICY, snapshot


def signal(ticker="ONE", **updates):
    return dict({"tag": "ACCUMULATION", "ticker": ticker, "class": "AS_REPORTED",
                 "security_key": "US:" + ticker + ":COMMON", "id": "R" + ticker, "new": 1,
                 "bootstrap": False, "approved": "2026-12-24T03:10:00+00:00"}, **updates)


class SignalBacktest(unittest.TestCase):
    def setUp(self):
        self.days = calendar("2026-12-23", "2027-01-05", HOLIDAYS)
        self.bars = {t: {d: [10, 11] for d in self.days} for t in ("ONE", "TWO", "SPY")}
        self.eligible = pick([signal()], self.days)[0]
        self.enrollment = dict(policy=POLICY, delays=BOOKS, simulation_only=True, start="2026-12-22T18:00:00Z")

    def test_selection(self):
        rows = [signal(), signal(), signal("TWO", tag="DISTRIBUTION"), signal("NO", tag="MIXED"),
                signal("LATE", **{"class": "RECONSTRUCTED"}), signal("OLD", new=0),
                signal("HOLD", **{"class": "CLOSED_END_FUND"}), signal("ADR", **{"class": "FOREIGN_ORDINARY"})]
        actual, _ = pick(rows, self.days, True)
        self.assertEqual([r["ticker"] for r in actual], ["ONE"])
        rebuilt, _ = pick(rows, self.days, True, True)
        self.assertEqual({r["ticker"] for r in rebuilt}, {"ONE", "LATE"})
        self.assertEqual(len(rebuilt), 2)

    def test_new_york_evening_and_holiday(self):
        self.assertEqual(self.eligible[0]["entry"], "2026-12-24")
        result = simulate(self.eligible, self.bars, self.days, horizon=1, delay=1)
        self.assertEqual(result["trades"][0]["entry"], "2026-12-28")
        self.assertEqual(result["trades"][0]["exit"], "2026-12-28")

    def test_round_trip_and_same_day_benchmark(self):
        out, spy = matched(self.eligible, self.bars, self.days)
        self.assertAlmostEqual(out["net"], 1000 * (1.1 * .999 / 1.001 - 1))
        self.assertAlmostEqual(out["nav"], 10000 + out["net"])
        self.assertAlmostEqual(out["costs"], out["gross"] - out["net"])
        self.assertAlmostEqual(spy["net"], out["net"])
        self.assertEqual(out["trades"][0]["exit"], "2026-12-31")
        self.assertEqual(position(11, 1000, 10, True, 1), (90, 990, 1))

    def test_missing_or_impossible_prices(self):
        self.bars["ONE"].pop("2026-12-28")
        with self.assertRaisesRegex(ValueError, "missing_or_invalid_quote"):
            prices_checked({"bars": self.bars}, self.days, self.eligible)
        with self.assertRaisesRegex(ValueError, "invalid_order"):
            position(float("nan"), 1000, 10, False, 1)

    def test_censoring_and_drawdown(self):
        self.bars["ONE"]["2026-12-24"][1] = 8
        out = simulate(self.eligible, self.bars, self.days[:2])
        self.assertIsNone(out["net"])
        self.assertEqual(len(out["open_positions"]), 1)
        self.assertAlmostEqual(out["max_drawdown_pct"], (9000 + 800 / 1.001) / 100 - 100)
        self.assertEqual(simulate([], self.bars, self.days)["nav"], 10000)

    def test_slots_do_not_reuse_close_cash_at_open(self):
        orders = pick([signal(), signal("TWO")], self.days)[0]
        with self.assertRaisesRegex(ValueError, "capital"):
            simulate(orders, self.bars, self.days, horizon=1, capital=1000)

    def test_paper_history_no_backfill_or_missing_marks(self):
        old = signal(approved="2026-12-13T03:00:00Z")
        now = datetime(2027, 1, 6, 15, tzinfo=timezone.utc)
        data = {"archive": "demo", "signals": [old]}
        a = snapshot(self.enrollment, data, now)
        self.assertEqual(a["books"]["next_session"]["status"], "AWAITING_SIGNAL")
        data["signals"].append(signal())
        b = snapshot(self.enrollment, data, now)
        self.assertEqual(b["books"]["next_session"]["status"], "AWAITING_VERIFIED_PRICES")
        bars = {k: [dict(session=d, open=10, close=11, available_at=d+"T23:00:00Z")
                    for d in self.days] for k in ("US:ONE:COMMON", "BENCHMARK:SPY")}
        c = snapshot(self.enrollment, data, now, bars)
        self.assertEqual(c["books"]["next_session"]["stock"]["closed"], 1)
        self.assertEqual(c["books"]["one_session_later"]["stock"]["trades"][0]["entry"], "2026-12-28")
        del bars["BENCHMARK:SPY"][2]
        with self.assertRaisesRegex(ValueError, "incomplete_matched"):
            snapshot(self.enrollment, data, now, bars)
