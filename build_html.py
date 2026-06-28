#!/usr/bin/env python3
"""Render subscriptions.json into a self-contained dark dashboard (subscriptions.html).

Falls back to subscriptions.sample.json if you haven't created your own yet.
Re-run after editing the data:  python3 build_html.py
No external assets/CDN — works offline.
"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "subscriptions.json")
if not os.path.exists(DATA):
    DATA = os.path.join(HERE, "subscriptions.sample.json")
OUT = os.path.join(HERE, "subscriptions.html")

CAT_COLOR = {
    "AI/Software": "#7dd3fc",
    "Phone/Utility": "#fbbf24",
    "Insurance/Protection": "#f0abfc",
    "Health/Wellness": "#34d399",
    "Education/Community": "#fb7185",
    "Business": "#a3a3a3",
}


def money(x):
    return f"${x:,.2f}"


def esc(s):
    return html.escape(str(s))


def main():
    d = json.load(open(DATA))
    active = sorted(d["active"], key=lambda x: -x["monthly_usd"])
    unconf = d.get("active_amount_unconfirmed", [])

    conf_m = sum(s["monthly_usd"] for s in active if s.get("in_total"))
    conf_y = conf_m * 12
    est_m = sum(s["monthly_usd"] for s in unconf)
    all_m = conf_m + est_m

    cats = {}
    for s in active:
        cats[s["category"]] = cats.get(s["category"], 0) + s["monthly_usd"]
    cats = dict(sorted(cats.items(), key=lambda kv: -kv[1]))
    cmax = max(cats.values()) if cats else 1
    mmax = max((s["monthly_usd"] for s in active), default=1) or 1

    def cat_dot(c):
        return f'<span class="dot" style="background:{CAT_COLOR.get(c, "#888")}"></span>'

    P = []
    A = P.append
    A('<!doctype html><html lang="en"><head><meta charset="utf-8">')
    A('<meta name="viewport" content="width=device-width,initial-scale=1">')
    A('<title>Subscriptions — Financial Overview</title>')
    A("""<style>
:root{
  --bg:#0d0f14; --panel:#161a23; --panel2:#1c2230; --line:#283042;
  --ink:#e8eaf0; --muted:#8a93a8; --faint:#5b6478;
  --green:#34d399; --amber:#fbbf24; --rose:#fb7185; --blue:#7dd3fc;
}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(1200px 600px at 70% -10%,#18203033,transparent),var(--bg);
  color:var(--ink);font:15px/1.5 ui-sans-serif,system-ui,'Segoe UI',Roboto,sans-serif;
  -webkit-font-smoothing:antialiased;padding:48px 24px 80px}
.wrap{max-width:1040px;margin:0 auto}
h1{font-family:Georgia,'Iowan Old Style',serif;font-weight:600;font-size:34px;letter-spacing:-.01em;margin:0 0 6px}
.sub{color:var(--muted);font-size:13.5px;margin:0 0 32px}
.num{font-variant-numeric:tabular-nums;font-family:ui-monospace,'SF Mono',Menlo,monospace}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:14px}
.card{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);
  border-radius:16px;padding:20px 22px}
.card .lbl{color:var(--muted);font-size:12.5px;text-transform:uppercase;letter-spacing:.08em;margin-bottom:10px}
.card .big{font-size:34px;font-weight:700}
.card .yr{color:var(--muted);font-size:13.5px;margin-top:4px}
.card.hero .big{color:var(--green)}
.card.est .big{color:var(--amber)}
.card.all{border-color:#34d39955;box-shadow:0 0 0 1px #34d39922 inset}
.card.all .big{color:#fff}
h2{font-size:13px;text-transform:uppercase;letter-spacing:.1em;color:var(--faint);
  margin:38px 0 14px;font-weight:700}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:12px 16px;border-bottom:1px solid var(--line);vertical-align:middle}
th{color:var(--muted);font-size:11.5px;text-transform:uppercase;letter-spacing:.06em;font-weight:600;background:#11151d}
tr:last-child td{border-bottom:none}
td.r,th.r{text-align:right}
.svc{font-weight:600}
.meta{color:var(--muted);font-size:12.5px}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:8px;vertical-align:middle}
.badge{display:inline-block;font-size:11px;padding:2px 8px;border-radius:999px;border:1px solid var(--line);
  color:var(--muted);background:#0e121a}
.badge.weekly{color:#fff;background:#fb718522;border-color:#fb718577}
.badge.annual{color:var(--blue);border-color:#7dd3fc55}
.bar{height:6px;border-radius:4px;background:#2a3346;overflow:hidden}
.bar > i{display:block;height:100%;border-radius:4px}
.amt{font-weight:700}
.totrow td{background:#11161f;font-weight:700;border-top:1px solid var(--line)}
.catrow{display:flex;align-items:center;gap:12px;padding:10px 18px;border-bottom:1px solid var(--line)}
.catrow:last-child{border-bottom:none}
.catname{width:190px;font-size:13.5px}
.catbarwrap{flex:1}
.catval{width:110px;text-align:right;font-weight:600}
.tag{font-size:11px;padding:1px 7px;border-radius:6px;background:#0e121a;border:1px solid var(--line);color:var(--muted)}
.warn{color:var(--amber)}
.muted{color:var(--muted)}
.strike{color:var(--faint)}
.note{font-size:12.5px;color:var(--muted);max-width:460px}
.foot{margin-top:40px;color:var(--faint);font-size:12.5px;border-top:1px solid var(--line);padding-top:18px}
code{background:#0e121a;border:1px solid var(--line);border-radius:6px;padding:1px 6px;font-size:12.5px}
@media(max-width:720px){.cards{grid-template-columns:1fr}.catname{width:120px}}
</style></head><body><div class="wrap">""")

    A(f"<h1>Subscriptions &mdash; Financial Overview</h1>")
    A(f'<p class="sub">{esc(d["_meta"]["owner"])} &middot; generated {esc(d["_meta"]["generated"])} '
      f'&middot; {esc(d["_meta"].get("source", ""))}</p>')

    A('<div class="cards">')
    A(f'<div class="card hero"><div class="lbl">Confirmed / month</div>'
      f'<div class="big num">{money(conf_m)}</div><div class="yr num">{money(conf_y)} / yr</div></div>')
    A(f'<div class="card est"><div class="lbl">Unconfirmed (est.)</div>'
      f'<div class="big num">{money(est_m)}</div><div class="yr num">{money(est_m*12)} / yr</div></div>')
    A(f'<div class="card all"><div class="lbl">All-in estimate</div>'
      f'<div class="big num">{money(all_m)}</div><div class="yr num">{money(all_m*12)} / yr</div></div>')
    A('</div>')

    A('<h2>Where it goes &mdash; confirmed spend by category</h2>')
    A('<div class="panel">')
    for c, v in cats.items():
        w = max(3, v / cmax * 100)
        col = CAT_COLOR.get(c, "#888")
        A(f'<div class="catrow"><div class="catname">{cat_dot(c)}{esc(c)}</div>'
          f'<div class="catbarwrap"><div class="bar"><i style="width:{w:.1f}%;background:{col}"></i></div></div>'
          f'<div class="catval num">{money(v)}</div></div>')
    A('</div>')

    A('<h2>Confirmed active subscriptions</h2>')
    A('<div class="panel"><table><thead><tr>'
      '<th>Service</th><th>Price</th><th>Cadence</th><th class="r">&asymp; / month</th>'
      '<th>Started</th><th>Last charge</th></tr></thead><tbody>')
    for s in active:
        bw = max(4, s["monthly_usd"] / mmax * 100)
        col = CAT_COLOR.get(s["category"], "#888")
        cad = s["cadence"]
        bcl = "weekly" if cad == "weekly" else ("annual" if cad == "annual" else "")
        A('<tr>'
          f'<td class="svc">{cat_dot(s["category"])}{esc(s["service"])}</td>'
          f'<td class="num meta">{esc(s["price_raw"])}</td>'
          f'<td><span class="badge {bcl}">{esc(cad)}</span></td>'
          f'<td class="r"><div class="amt num">{money(s["monthly_usd"])}</div>'
          f'<div class="bar" style="margin-top:5px"><i style="width:{bw:.1f}%;background:{col}"></i></div></td>'
          f'<td class="meta">{esc(s["started"])}</td>'
          f'<td class="meta num">{esc(s.get("last_charge",""))}</td>'
          '</tr>')
    A(f'<tr class="totrow"><td>Total</td><td></td><td></td>'
      f'<td class="r num">{money(conf_m)}</td><td></td><td></td></tr>')
    A('</tbody></table></div>')

    if unconf:
        A('<h2 class="warn">&#9888; Active &mdash; amount needs verifying</h2>')
        A('<div class="panel"><table><thead><tr>'
          '<th>Service</th><th>Listed price</th><th class="r">&asymp; / month (est)</th><th>Note</th>'
          '</tr></thead><tbody>')
        for s in unconf:
            A('<tr>'
              f'<td class="svc">{cat_dot(s["category"])}{esc(s["service"])}</td>'
              f'<td class="num meta">{esc(s["price_raw"])}</td>'
              f'<td class="r amt num warn">{money(s["monthly_usd"])}</td>'
              f'<td class="note">{esc(s["evidence"])}</td>'
              '</tr>')
        A('</tbody></table></div>')

    trials = d.get("free_trials_watch", [])
    if trials:
        A('<h2>Free trials to watch (auto-convert)</h2>')
        A('<div class="panel"><table><thead><tr>'
          '<th>Service</th><th>Trial started</th><th>Converts</th><th class="r">Then</th><th>Note</th>'
          '</tr></thead><tbody>')
        for t in trials:
            A(f'<tr><td class="svc">{esc(t["service"])}</td>'
              f'<td class="meta num">{esc(t["trial_started"])}</td>'
              f'<td class="meta num">{esc(t["converts"])}</td>'
              f'<td class="r meta num">{esc(t["then"])}</td>'
              f'<td class="note">{esc(t["note"])}</td></tr>')
        A('</tbody></table></div>')

    ended = d.get("recently_ended_or_lapsed", [])
    if ended:
        A('<h2>Recently ended / lapsed</h2>')
        A('<div class="panel"><table><thead><tr>'
          '<th>Service</th><th>Status</th><th class="r">Date</th></tr></thead><tbody>')
        for s in ended:
            extra = f' <span class="tag">was {esc(s["was"])}</span>' if s.get("was") else ""
            A(f'<tr><td class="svc strike">{esc(s["service"])}</td>'
              f'<td class="meta">{esc(s["status"])}{extra}</td>'
              f'<td class="r meta num">{esc(s["date"])}</td></tr>')
        A('</tbody></table></div>')

    other = d.get("other_recurring_payments_not_subscriptions", [])
    onetime = d.get("large_one_time_purchases", [])
    if other or onetime:
        A('<h2>Other &amp; one-time</h2>')
        A('<div class="panel"><table><tbody>')
        for s in other:
            A(f'<tr><td class="svc">{esc(s["service"])}</td><td class="note">{esc(s["note"])}</td></tr>')
        for s in onetime:
            A(f'<tr><td class="svc">{esc(s["service"])} '
              f'<span class="tag">{esc(s["amount"])} &middot; {esc(s["date"])}</span></td>'
              f'<td class="note">{esc(s["note"])}</td></tr>')
        A('</tbody></table></div>')

    A('<p class="foot">Generated from <code>subscriptions.json</code> &middot; '
      'edit that file &amp; run <code>python3 build_html.py</code> to refresh &middot; '
      'run <code>./scan.sh</code> to re-scan your inbox for new subscriptions.</p>')
    A('</div></body></html>')

    open(OUT, "w").write("\n".join(P))
    print("Wrote", OUT, "(source:", os.path.basename(DATA) + ")")


if __name__ == "__main__":
    main()
