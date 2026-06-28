# 🧾 Subscription Scanner

> **I pointed Claude at my inbox and it found ≈ $6,954/year in subscriptions I'd forgotten I was paying for.**
> Scanning my email with Claude Code turned a vague "I should cancel some stuff" into a line-item ledger — including a trial that had quietly converted to **$9.71/week**, a service whose payment had been silently failing for months, and several charges I'd lost track of entirely.

This repo is the small, local-first toolkit behind that audit. It reads the **receipts already sitting in your inbox**, normalizes every subscription to a true monthly cost, and renders a clean dark dashboard you can act on.

![Sample dashboard](docs/sample-dashboard.png)

*(Screenshot is generated from fictional `subscriptions.sample.json` — not real data.)*

---

## Why this works

Every active **monthly** subscription emails you a receipt at least once a month, and annual ones once a year. So your inbox is already a complete, dated ledger of what you pay for — it's just scattered across hundreds of "Your receipt from…", "payment confirmation", and "your subscription will renew" emails. This toolkit pulls those together.

The method (run by an LLM like [Claude Code](https://claude.com/claude-code), or by hand):

1. **Scan** your mailbox for billing-shaped mail over the last ~14 months (`scan.sh`).
2. **Read the actual receipts** to extract the exact amount, cadence, and whether each is active, a converting trial, or already cancelled.
3. **Record** the findings in `subscriptions.json` (the source of truth).
4. **Render** a markdown report (`build_report.py`) and an HTML dashboard (`build_html.py`).

Because everything is generated from one JSON file, re-running it next month is a single command — no spreadsheet rot.

## What it surfaces

- ✅ **Confirmed** active subscriptions with exact, receipt-verified amounts → true monthly & annual totals
- ⚠️ **Active but amount-unconfirmed** (billed outside your inbox) — flagged for a 2-minute manual check
- ⏳ **Free trials about to auto-convert** — cancel-by dates so they don't sneak through
- 🔻 **Recently ended / lapsing** — including payments that are *silently failing*
- 🧮 **One-time** large purchases kept separate so they don't distort the monthly number

## Quickstart

```bash
# 1. (optional) see the demo immediately with the bundled fictional data
python3 build_html.py        # writes subscriptions.html
python3 build_report.py      # writes SUBSCRIPTIONS.md

# 2. make it yours
cp subscriptions.sample.json subscriptions.json
# edit subscriptions.json with your real subscriptions
python3 build_html.py && python3 build_report.py
```

### Auto-discover from your inbox (optional)

`scan.sh` uses the [`himalaya`](https://github.com/pimalaya/himalaya) CLI email client to list billing-shaped mail and group it by sender, so you can spot subscriptions you forgot to record:

```bash
./scan.sh                      # last ~14 months
./scan.sh 2025-01-01 2026-01-01
MAIL_FOLDER="[Gmail]/All Mail" ./scan.sh   # set your provider's folder
```

Then read any new sender's latest receipt for the amount, add it to `subscriptions.json`, and re-render. (This is exactly the loop an agent like Claude Code can run end-to-end.)

## Files

| File | Purpose |
|---|---|
| `subscriptions.json` | **Your** source of truth (git-ignored). Copy from the sample to start. |
| `subscriptions.sample.json` | Fictional example data so the demo runs out of the box. |
| `build_html.py` | Renders `subscriptions.html` — self-contained dark dashboard, no CDN. |
| `build_report.py` | Renders `SUBSCRIPTIONS.md` — plain-text report. |
| `scan.sh` | Discovers billing mail via `himalaya` and groups it by sender. |

## Privacy

Everything runs **locally**. Your real `subscriptions.json`, the generated `subscriptions.html`/`SUBSCRIPTIONS.md`, and any screenshots are **git-ignored** so they never get committed. The only data shipped in this repo is the clearly-fictional sample.

## Data schema

`subscriptions.json` is plain JSON. Each entry under `active` / `active_amount_unconfirmed`:

```json
{
  "service": "VPN",
  "category": "AI/Software",
  "price_raw": "$13.99/mo",
  "cadence": "monthly",          // monthly | annual | weekly | onetime
  "monthly_usd": 13.99,          // normalized monthly cost (used for totals)
  "confidence": "confirmed",     // confirmed | estimate
  "in_total": true,              // include in the headline confirmed total?
  "started": "pre-2025",
  "last_charge": "2026-01-05",
  "evidence": "Plus 1-month subscription, total $13.99; auto-renews"
}
```

`build_html.py`/`build_report.py` also read `free_trials_watch`, `recently_ended_or_lapsed`, `other_recurring_payments_not_subscriptions`, and `large_one_time_purchases` — see the sample for the shape.

## License

MIT — see [LICENSE](LICENSE).

---

<sub>The $6,954/year headline is the total annual subscription spend the scan surfaced for one real inbox (confirmed + estimated), including forgotten, auto-converted, and about-to-renew charges. Your mileage will vary — but you'll finally *see* it.</sub>
