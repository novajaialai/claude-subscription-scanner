#!/usr/bin/env python3
"""Generate SUBSCRIPTIONS.md from subscriptions.json (the source of truth).

Falls back to subscriptions.sample.json if you haven't created your own yet.
Re-run after editing the data:  python3 build_report.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "subscriptions.json")
if not os.path.exists(DATA):
    DATA = os.path.join(HERE, "subscriptions.sample.json")
OUT = os.path.join(HERE, "SUBSCRIPTIONS.md")


def money(x):
    return f"${x:,.2f}"


def main():
    d = json.load(open(DATA))
    active = d["active"]
    unconf = d.get("active_amount_unconfirmed", [])

    confirmed_monthly = sum(s["monthly_usd"] for s in active if s.get("in_total"))
    confirmed_annual = confirmed_monthly * 12
    est_monthly = sum(s["monthly_usd"] for s in unconf)
    allin_monthly = confirmed_monthly + est_monthly

    L = []
    A = L.append
    A(f"# Subscriptions — Financial Overview")
    A("")
    A(f"*{d['_meta']['owner']} · generated {d['_meta']['generated']} · {d['_meta'].get('source','')}*")
    A("")
    A("## Bottom line")
    A("")
    A(f"| | Monthly | Annual |")
    A(f"|---|--:|--:|")
    A(f"| **Confirmed recurring subscriptions** | **{money(confirmed_monthly)}** | **{money(confirmed_annual)}** |")
    A(f"| Active but amount unconfirmed (est.) | {money(est_monthly)} | {money(est_monthly*12)} |")
    A(f"| **All-in estimate** | **{money(allin_monthly)}** | **{money(allin_monthly*12)}** |")
    A("")
    A("> Confirmed = exact amount pulled from a receipt. Estimates are flagged below and "
      "should be verified at the source.")
    A("")

    A("## Confirmed active subscriptions")
    A("")
    A("| Service | Category | Price | Cadence | ≈ / month | Started | Last charge |")
    A("|---|---|--:|---|--:|---|---|")
    for s in sorted(active, key=lambda x: -x["monthly_usd"]):
        A(f"| {s['service']} | {s['category']} | {s['price_raw']} | {s['cadence']} | "
          f"{money(s['monthly_usd'])} | {s['started']} | {s.get('last_charge','')} |")
    A(f"| **TOTAL** | | | | **{money(confirmed_monthly)}** | | |")
    A("")

    if unconf:
        A("## Active — amount needs verifying")
        A("")
        A("| Service | Category | Listed price | ≈ / month (est) | Started | Note |")
        A("|---|---|--:|--:|---|---|")
        for s in unconf:
            A(f"| {s['service']} | {s['category']} | {s['price_raw']} | {money(s['monthly_usd'])} | "
              f"{s.get('started','')} | {s['evidence']} |")
        A("")

    trials = d.get("free_trials_watch", [])
    if trials:
        A("## Free trials to watch (will auto-convert)")
        A("")
        A("| Service | Trial started | Converts | Then | Note |")
        A("|---|---|---|--:|---|")
        for t in trials:
            A(f"| {t['service']} | {t['trial_started']} | {t['converts']} | {t['then']} | {t['note']} |")
        A("")

    ended = d.get("recently_ended_or_lapsed", [])
    if ended:
        A("## Recently ended / lapsed (not charging — or about to stop)")
        A("")
        A("| Service | Status | Date |")
        A("|---|---|---|")
        for s in ended:
            extra = f" (was {s['was']})" if s.get("was") else ""
            A(f"| {s['service']} | {s['status']}{extra} | {s['date']} |")
        A("")

    other = d.get("other_recurring_payments_not_subscriptions", [])
    onetime = d.get("large_one_time_purchases", [])
    if other or onetime:
        A("## Other (not service subscriptions)")
        A("")
        for s in other:
            A(f"- **{s['service']}** — {s['note']}")
        for s in onetime:
            A(f"- **{s['service']}** — {s['amount']} on {s['date']} — {s['note']}")
        A("")

    open(OUT, "w").write("\n".join(L))
    print(f"Wrote {OUT}")
    print(f"Confirmed: {money(confirmed_monthly)}/mo  ({money(confirmed_annual)}/yr)")
    print(f"All-in est: {money(allin_monthly)}/mo  ({money(allin_monthly*12)}/yr)")


if __name__ == "__main__":
    main()
