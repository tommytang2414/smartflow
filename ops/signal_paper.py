"""Forward paper portfolios from approved research only. Manual, offline, never routes orders."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from ops.review_signals import extract, require, save
from ops.signal_backtest import calendar, matched, pick
from smartflow.research.common import canonical, digest, read_json, stamp, utc
from smartflow.research.prices import NY, load

# NYSE trading calendar, https://www.nyse.com/trade/hours-calendars
HOLIDAYS = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26",
            "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}
POLICY = {"capital": 10000, "ticket": 1000, "bp": 10, "horizon": 5}
BOOKS = {"next_session": 0, "one_session_later": 1}


def enroll(root, now):
    path = root / "enrollment.json"
    require(not path.exists(), "already_enrolled")
    save(path, {"start": stamp(now), "simulation_only": True, "policy": POLICY, "delays": BOOKS,
                "selection": "approved_new_resolved_common_accumulation", "funding": "hypothetical_USD",
                "calendar_end": "2027-12-31", "scheduled": False})


def select_orders(signals, days, delay):
    selected, decisions = pick(signals, days, fresh=True, repaired=False)
    orders, live = [], {}
    for r in selected:
        i = days.index(r["entry"]) + delay
        live = {k: v for k, v in live.items() if v >= i}
        if r["ticker"] in live or len(live) >= POLICY["capital"] // POLICY["ticket"]:
            for d in decisions:
                if d["run"] == r["id"] and d["ticker"] == r["ticker"]:
                    d["reason"] = "OVERLAP_OR_SLOT_LIMIT"
            continue
        require(i + POLICY["horizon"] <= len(days), "extend_reviewed_calendar")
        live[r["ticker"]] = i + POLICY["horizon"] - 1
        orders.append(dict(r, entry=days[i]))
    return orders, decisions


def snapshot(enrollment, data, now, series=None):
    require(enrollment["policy"] == POLICY and enrollment["delays"] == BOOKS and
            enrollment["simulation_only"] is True, "enrollment_policy_changed")
    start = utc(enrollment["start"])
    first = start.astimezone(NY).date().isoformat()
    today = now.astimezone(NY).date().isoformat()
    require("2026-12-22" <= first <= today <= "2027-12-31" and now >= start, "outside_calendar")
    days = calendar(first, "2027-12-31", HOLIDAYS)
    done = [d for d in days if d < today]
    reports = [r for r in data["signals"] if start < utc(r["approved"]) <= now]
    books = {}
    for name, lag in BOOKS.items():
        orders, decisions = select_orders(reports, days, lag)
        due = [r for r in orders if r["entry"] in done]
        book = {"orders": orders, "decisions": decisions, "status": "AWAITING_SIGNAL",
                "stock": None, "spy": None}
        if not due:
            book.update(status="AWAITING_SESSION" if orders else "AWAITING_SIGNAL",
                        stock={"cash": POLICY["capital"], "closed": 0, "net": None, "open_positions": []})
        elif series is None:
            book["status"] = "AWAITING_VERIFIED_PRICES"
        else:
            quotes = {}
            for ticker, key in [("SPY", "BENCHMARK:SPY")] + [(r["ticker"], r["security_key"]) for r in due]:
                require(key in series, "missing_verified_listing:" + key)
                quotes[ticker] = {v["session"]: [float(v["open"]), float(v["close"])]
                                  for v in series[key] if utc(v["available_at"]) <= now}
            for r in due:
                i = done.index(r["entry"])
                require(all(d in quotes[k] for d in done[i:i+POLICY["horizon"]] for k in (r["ticker"], "SPY")),
                        "incomplete_matched_sessions")
            stock, spy = matched(due, quotes, done, **POLICY)
            book.update(status="MARKED", stock=stock, spy=spy)
        books[name] = book
    return {"observed": stamp(now), "through": done[-1] if done else None,
            "enrollment_sha256": digest(canonical(enrollment)), "archive": data["archive"],
            "new_approved": len({r["id"] for r in reports}), "books": books}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("archive", type=Path)
    p.add_argument("--enroll", action="store_true")
    p.add_argument("--prices", type=Path, help="Existing verified private bundle only")
    p.add_argument("--aliases", type=Path, default=Path("config/research-aliases-us.json"))
    args = p.parse_args()
    data = extract(args.archive)
    now = datetime.now(timezone.utc)
    series = load(args.prices, read_json(args.aliases), now) if args.prices else None
    if args.enroll:
        enroll(args.root, now)
    result = snapshot(read_json(args.root / "enrollment.json"), data, now, series)
    result["history"] = [{"id": r["id"], "report": r["report_sha256"]} for r in data["runs"]]
    prior = sorted(args.root.glob("paper-*.json"))
    if prior:
        old = read_json(prior[-1])
        require(old["enrollment_sha256"] == result["enrollment_sha256"] and
                result["history"][:len(old["history"])] == old["history"], "changed_history")
    path = args.root / now.strftime("paper-%Y%m%dT%H%M%SZ.json")
    save(path, result)
    print(path, {k: b["status"] for k, b in result["books"].items()})


if __name__ == "__main__":
    main()
