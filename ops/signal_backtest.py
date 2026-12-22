"""Private USD long-only simulation. No order routing or quote downloads."""
from __future__ import annotations

import argparse
import math
from datetime import date, timedelta
from pathlib import Path

from ops.review_signals import require, save, write_csv
from smartflow.research.common import file_hash, read_json, utc
from smartflow.research.prices import NY


def calendar(start, end, holidays):
    day, last = date.fromisoformat(start), date.fromisoformat(end)
    days = []
    while day <= last:
        if day.weekday() < 5 and day.isoformat() not in holidays:
            days.append(day.isoformat())
        day += timedelta(days=1)
    return days


def pick(signals, sessions, fresh=False, repaired=False):
    seen, accepted, decisions = set(), [], []
    for r in sorted(signals, key=lambda x: (x["approved"], x["id"], x["ticker"])):
        if r["tag"] != "ACCUMULATION":
            continue
        day = utc(r["approved"]).astimezone(NY).date().isoformat()
        entry = next((d for d in sessions if d > day), None)
        key = (r["security_key"], entry)
        if r["class"] != "AS_REPORTED" and not (repaired and r["class"] == "RECONSTRUCTED"):
            reason = "EXCLUDED_" + r["class"]
        elif fresh and (r["bootstrap"] or not r["new"]):
            reason = "BACKLOG_OR_REPRINT"
        elif entry is None:
            reason = "AWAIT_NEXT_SESSION"
        elif key in seen:
            reason = "DUPLICATE_ENTRY"
        else:
            reason = "SELECTED"
            seen.add(key)
            accepted.append(dict(r, entry=entry))
        decisions.append({"run": r["id"], "ticker": r["ticker"], "approved": r["approved"],
                          "entry": entry, "reason": reason})
    return accepted, decisions


def position(opening, ticket, bp, whole, minimum):
    # Baseline bp includes fees AND execution friction. Minimum is an alternate
    # all-in cash charge floor per side, not an extra brokerage commission.
    require(math.isfinite(opening) and opening > 0 and ticket > minimum >= 0
            and 0 <= bp < 10000, "invalid_order_inputs")
    rate = bp / 10000
    qty = min(ticket / (1 + rate), ticket - minimum) / opening
    qty = math.floor(qty) if whole else qty
    require(qty > 0, "cannot_afford_share")
    principal = opening * qty
    return qty, principal, max(minimum, principal * rate)


def simulate(signals, quotes, days, horizon=5, bp=10, delay=0, whole=False, minimum=0,
             capital=10000, ticket=1000):
    require(horizon > 0 and delay >= 0 and capital >= ticket > 0, "invalid_policy")
    cash = peak = capital
    active, trades, history, waiting = {}, [], [], []
    by_entry = {}
    for r in signals:
        i = days.index(r["entry"]) + delay
        if i >= len(days):
            waiting.append(r["ticker"])
        else:
            by_entry.setdefault(days[i], []).append((r, i))
    for index, day in enumerate(days):
        # Opening auctions occur before today's closing sales. No same-day
        # recycling or future knowledge of exit prices when sizing.
        for r, i in by_entry.get(day, []):
            t = r["ticker"]
            require(t not in active and cash >= ticket - 1e-8, "overlap_or_capital_exhausted")
            opening = quotes[t][day][0]
            qty, principal, fee = position(opening, ticket, bp, whole, minimum)
            cash -= principal + fee
            active[t] = dict(ticker=t, run=r["id"], entry=day, opening=opening, qty=qty,
                             principal=principal, entry_cost=fee, exit_index=i + horizon - 1)
        close_value = 0
        for t, pos in list(active.items()):
            price = quotes[t][day][1]
            require(math.isfinite(price) and price > 0, "invalid_close")
            value = pos["qty"] * price
            if index < pos["exit_index"]:
                close_value += value
                continue
            cost = max(minimum, value * bp / 10000)
            gross = value - pos["principal"]
            net = gross - pos["entry_cost"] - cost
            cash += value - cost
            trades.append(dict(pos, exit=day, close=price, exit_cost=cost, gross=gross,
                               net=net, return_pct=net / ticket * 100))
            del active[t]
        end = cash + close_value
        peak = max(peak, end)
        history.append(dict(day=day, cash=cash, marked_positions=close_value, equity=end,
                            drawdown_pct=100 * (end / peak - 1)))
    realized = sum(t["net"] for t in trades)
    require(active or abs(cash - capital - realized) < 1e-6, "cash_reconciliation")
    count = len(trades)
    return dict(orders=len(signals), closed=count, pending=waiting, open_positions=list(active.values()),
                gross=sum(t["gross"] for t in trades), costs=sum(t["entry_cost"] + t["exit_cost"] for t in trades),
                net=realized if count else None, avg_pct=realized / (ticket * count) * 100 if count else None,
                wins=sum(t["net"] > 0 for t in trades), win_pct=100 * sum(t["net"] > 0 for t in trades) / count if count else None,
                nav=history[-1]["equity"] if history else capital,
                max_drawdown_pct=min((d["drawdown_pct"] for d in history), default=0),
                trades=trades, daily=history)


def matched(signals, quotes, days, **params):
    stock = simulate(signals, quotes, days, **params)
    # Retain each equity's slot so overlapping benchmark legs stay separate.
    proxy = {r["ticker"]: quotes["SPY"] for r in signals}
    benchmark = simulate(signals, proxy, days, **params)
    for leg, spy in zip(stock["trades"], benchmark["trades"], strict=True):
        require(all(leg[k] == spy[k] for k in ("run", "ticker", "entry", "exit")), "benchmark_mismatch")
        leg.update(spy_open=spy["opening"], spy_close=spy["close"], spy_net=spy["net"],
                   excess=leg["net"] - spy["net"], spy_qty=spy["qty"])
    return stock, benchmark


def summary(stock, spy):
    closed = stock["closed"]
    return {"n": closed, "open": len(stock["open_positions"]), "wins": stock["wins"],
            "gross": stock["gross"] if closed else None, "cost": stock["costs"] if closed else None,
            "net": stock["net"], "avg_pct": stock["avg_pct"], "spy_net": spy["net"],
            "excess": stock["net"] - spy["net"] if closed else None,
            "marked_nav": stock["nav"], "spy_nav": spy["nav"],
            "max_dd_pct": stock["max_drawdown_pct"], "spy_max_dd_pct": spy["max_drawdown_pct"]}


def prices_checked(bundle, days, signals):
    quotes = bundle["bars"]
    require(sorted(quotes["SPY"]) == days, "incomplete_benchmark_calendar")
    for r in signals:
        i = days.index(r["entry"])
        for j, d in enumerate(days[i:i+21]):
            for ticker in (r["ticker"], "SPY"):
                values = quotes.get(ticker, {}).get(d)
                require(values and len(values) == 2 and all(isinstance(x, (float, int))
                        and math.isfinite(x) and x > 0 for x in (values if j < 2 else values[1:])),
                        "missing_or_invalid_quote:" + ticker + ":" + d)
    return quotes


def replay(source, out):
    evidence = read_json(source / "evidence.json")
    bundle = read_json(source / "quotes.json")
    # Deliberately limited to this historical study, checked against NYSE.
    require(bundle["through"] == "2026-12-21", "verify_other_market_calendars")
    days = calendar("2026-10-08", bundle["through"], {"2026-11-26"})
    require(all("2026-10-07" <= utc(r["approved"]).astimezone(NY).date().isoformat()
                <= days[-1] for r in evidence["signals"]), "out_of_study_report")
    results, orders, choices, curve = [], [], [], []
    for cohort, fresh, repaired in (("original_new", True, False), ("original_incl_backlog", False, False),
                                     ("repaired_new", True, True), ("combined_incl_backlog", False, True)):
        chosen, decisions = pick(evidence["signals"], days, fresh, repaired)
        choices.extend(dict(cohort=cohort, **d) for d in decisions)
        quotes = prices_checked(bundle, days, chosen)
        scenarios = {"base": {}, "next_open": {"delay": 1}, "whole_min1": {"whole": True, "minimum": 1},
                     **{"bp" + str(bp): {"bp": bp} for bp in (0, 5, 25, 50)}}
        for h in (1, 5, 20):
            for scenario, params in scenarios.items():
                stock, spy = matched(chosen, quotes, days, horizon=h, **params)
                results.append(dict(cohort=cohort, horizon=h, scenario=scenario, **summary(stock, spy)))
                if scenario != "base":
                    continue
                orders.extend(dict(cohort=cohort, horizon=h, **t) for t in stock["trades"])
                for d, s in zip(stock["daily"], spy["daily"], strict=True):
                    curve.append(dict(cohort=cohort, horizon=h, **d, spy_equity=s["equity"]))
                if stock["open_positions"]:
                    save(out / (cohort + "_" + str(h) + "_open.json"), {
                        "as_of": days[-1], "marked_in_nav": True, "excluded_from_realized": True,
                        "positions": stock["open_positions"], "spy_positions": spy["open_positions"]})
    write_csv(out / "decisions.csv", choices)
    write_csv(out / "trades.csv", orders)
    write_csv(out / "equity.csv", curve)
    write_csv(out / "summary.csv", results)
    save(out / "inputs.json", {key: file_hash(source / key) for key in
                              ("evidence.json", "quotes.json", "listings.json", "PROTOCOL.md")})
    for row in results:
        if row["scenario"] == "base":
            print(row["cohort"], row["horizon"], {k: round(v, 3) if isinstance(v, float) else v
                  for k, v in row.items() if k not in ("cohort", "horizon", "scenario")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    replay(args.source, args.out)
