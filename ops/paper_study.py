"""Matched, prospective USD paper pairs, independent of brokerage or research writes."""
from __future__ import annotations

import math
from datetime import datetime, time
from decimal import Decimal

from ops.review_signals import require
from ops.signal_backtest import calendar, position
from ops.signal_paper import BOOKS, HOLIDAYS, POLICY
from smartflow.research.common import stamp, utc
from smartflow.research.prices import NY

TARGET = 30
# NYSE published 2026-28 calendar. No observed 2028 New Year closure.
DAYS = calendar("2026-12-22", "2028-12-31", HOLIDAYS | {
    "2028-01-17", "2028-02-21", "2028-04-14", "2028-05-29", "2028-06-19",
    "2028-07-04", "2028-09-04", "2028-11-23", "2028-12-25"})
RULE = {"accounts": BOOKS, "policy": POLICY, "target_matched_closes": TARGET,
        "calendar_through": "2028-12-31", "price_only": True, "paper_only": True,
        "version": 1, "no_late_entry": True}


def sessions(approved):
    day = utc(approved).astimezone(NY).date().isoformat()
    i = next((i for i, d in enumerate(DAYS) if d > day), len(DAYS))
    require(i + max(BOOKS.values()) + POLICY["horizon"] <= len(DAYS), "extend_calendar")
    return {k: DAYS[i+lag:i+lag+POLICY["horizon"]] for k, lag in BOOKS.items()}


def cutoff(windows):
    day = datetime.fromisoformat(windows["next_session"][0]).date()
    return datetime.combine(day, time(9, 30), NY)


def cashflow(ratio, bp=POLICY["bp"]):
    # Normalized to an opening price of 1. No raw quote or share count saved.
    qty, principal, entry_fee = position(1, POLICY["ticket"], bp, False, 0)
    value = qty * ratio
    costs = entry_fee + value * bp / 10000
    return {"gross": value - principal, "cost": costs, "net": value - principal - costs}


def reserve(pairs, signal, proof, now):
    windows = sessions(signal["approved"])
    require(utc(signal["approved"]) <= now < cutoff(windows), "missed_first_open")
    require(len(pairs) < TARGET, "target_reserved")
    for pair in pairs:
        require(not set(proof["new_ids"]).intersection(pair["new_ids"]), "repeat_evidence")
        if pair["ticker"] == proof["ticker"]:
            require(pair["security_key"] == proof["security_key"], "ticker_reassigned")
            require(all(pair["legs"][k]["days"][-1] < windows[k][0] for k in BOOKS), "overlap")
    for name in BOOKS:
        free = POLICY["capital"]
        for pair in pairs:
            leg = pair["legs"][name]
            free += leg["stock"]["net"] if "stock" in leg else -POLICY["ticket"]
        require(free + 1e-8 >= POLICY["ticket"], "cash_reserved_or_exhausted")
    legs = {k: {"days": days, "marks": []} for k, days in windows.items()}
    pairs.append({**signal, "reserved_at": stamp(now), "legs": legs,
                  **{k: proof[k] for k in ("ticker", "security_key", "exchange", "new_ids")}})


def mark(leg, stock, spy, today):
    """Only a continuous prefix of matched, completed, positive-volume bars can settle."""
    if "stock" in leg:
        return
    due = [d for d in leg["days"] if d < today]
    if not due:
        return
    for i, day in enumerate(due):
        ratios = []
        for series in (stock, spy):
            rows = series["rows"]
            require(day in rows and Decimal(rows[day]["volume"]) > 0, "awaiting_matched_bar")
            ratio = float(Decimal(rows[day]["close"]) / Decimal(rows[due[0]]["open"]))
            require(math.isfinite(ratio) and ratio > 0, "invalid_ratio")
            ratios.append(ratio)
        if i < len(leg["marks"]):
            require(leg["marks"][i]["ratios"] == ratios, "provider_revision_review")
        else:
            leg["marks"].append({"date": day, "ratios": ratios,
                                 "sources": [x["source_sha256"] for x in (stock, spy)]})
    if len(leg["marks"]) == POLICY["horizon"]:
        leg["stock"], leg["spy"] = [cashflow(r) for r in leg["marks"][-1]["ratios"]]


def book_summary(pairs, name):
    legs = [p["legs"][name] for p in pairs]
    closed = [leg for leg in legs if "stock" in leg]
    result = {"reserved": len(legs), "closed": len(closed),
              "open_marked": sum(bool(x["marks"]) and "stock" not in x for x in legs),
              "unmarked": sum(not x["marks"] for x in legs)}
    for k in ("gross", "cost", "net"):
        result[k] = sum(x["stock"][k] for x in closed) if closed else None
    if closed:
        nets = [x["stock"]["net"] for x in closed]
        bench = sum(x["spy"]["net"] for x in closed)
        result.update(wins=sum(n > 0 for n in nets), spy_net=bench, excess=result["net"]-bench,
                      avg_net_pct=result["net"] * 100 / (len(nets)*POLICY["ticket"]),
                      net_without_best=result["net"]-max(nets),
                      net_at_25bp=sum(cashflow(x["marks"][-1]["ratios"][0], 25)["net"] for x in closed))
    return result


def max_drawdown(pairs, name):
    changes = {}
    for p in pairs:
        leg = p["legs"][name]
        last = 0
        for m in leg["marks"]:
            pnl = POLICY["ticket"] * (m["ratios"][0] / (1 + POLICY["bp"]/10000) - 1)
            if m["date"] == leg["days"][-1]:
                pnl = leg["stock"]["net"]
            changes[m["date"]] = changes.get(m["date"], 0) + pnl - last
            last = pnl
    peak = nav = POLICY["capital"]
    dd = 0
    for day in sorted(changes):
        nav += changes[day]
        peak = max(peak, nav)
        dd = min(dd, 100 * (nav / peak - 1))
    return dd


def metrics(pairs):
    require(len(pairs) <= TARGET, "too_many_pairs")
    n = sum(all("stock" in p["legs"][k] for k in BOOKS) for p in pairs)
    result = {"books": {k: book_summary(pairs, k) for k in BOOKS},
              "paired_closes": n, "target": TARGET, "comparison": None}
    if n == TARGET:
        for k in BOOKS:
            result["books"][k]["max_drawdown_pct"] = max_drawdown(pairs, k)
        early, late = result["books"].values()
        diffs = [p["legs"]["one_session_later"]["stock"]["net"] -
                 p["legs"]["next_session"]["stock"]["net"] for p in pairs]
        result["comparison"] = {"delayed_minus_normal": sum(diffs),
                                "delayed_wins": sum(x > 0 for x in diffs),
                                "ties": sum(x == 0 for x in diffs),
                                "excess_difference": late["excess"]-early["excess"],
                                "entry_dates": len({p["legs"]["next_session"]["days"][0] for p in pairs})}
    return result


def report(result):
    c = result["comparison"]
    require(c, "incomplete_sample")
    lines = ["# SmartFlow | 30 matched paper trades per strategy", "",
             "USD 1,000 per trade including buy costs. USD 10,000 per book. Five NYSE sessions.",
             "Price returns only. Each side costs 0.10%. SPY is an equal-ticket per-trade comparator,",
             "without a separately funded portfolio. It follows the same time slots and costs.",
             "Excludes taxes, distributions, FX and project expenses. No brokerage orders.", "",
             "| Entry | Wins | Gross | Costs | Net | SPY | Excess | Max DD % | Ex best | Net at 0.25% per side |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, b in result["books"].items():
        row = " | ".join(f"{b[field]:,.2f}" for field in
                         ("gross", "cost", "net", "spy_net", "excess", "max_drawdown_pct",
                          "net_without_best", "net_at_25bp"))
        lines.append(f"| {k} | {b['wins']} | {row} |")
    lines.extend(["", f"Delayed minus normal net P&L was USD {c['delayed_minus_normal']:+,.2f}. "
                  f"Delayed outperformed in {c['delayed_wins']} pairs with {c['ties']} ties. "
                  f"Difference after matched SPY was USD {c['excess_difference']:+,.2f}.",
                  f"The sample covers {c['entry_dates']} distinct initial entry dates. "
                  "Overlapping investments may not be independent. No inference of live profitability.", ""])
    return "\n".join(lines)
