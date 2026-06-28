#!/usr/bin/env bash
# Re-discover subscription/billing emails from your inbox (via the `himalaya` CLI)
# and group them by sender. Use this to catch NEW subscriptions, then update
# subscriptions.json by hand (or hand the output to an LLM to classify).
#
#   ./scan.sh [SINCE_YYYY-MM-DD] [UNTIL_YYYY-MM-DD]
#
# Defaults: last ~14 months -> tomorrow.
# Requires: himalaya (https://github.com/pimalaya/himalaya) configured for your mailbox,
#           python3. Adjust FOLDER for your provider (Gmail shown).
set -euo pipefail
SINCE="${1:-2025-04-30}"
UNTIL="${2:-$(date -d tomorrow +%Y-%m-%d)}"
FOLDER="${MAIL_FOLDER:-[Gmail]/All Mail}"

echo "Scanning '$FOLDER' for billing/subscription mail  $SINCE .. $UNTIL"
TMP="$(mktemp)"
: > "$TMP"
for kw in receipt subscription renew payment invoice billing membership; do
  himalaya envelope list -f "$FOLDER" -s 500 -o json \
    "subject $kw and after $SINCE and before $UNTIL" 2>/dev/null >> "$TMP" || true
  echo "" >> "$TMP"
done
for snd in stripe "google play" paypal apple; do
  himalaya envelope list -f "$FOLDER" -s 500 -o json \
    "from $snd and after $SINCE and before $UNTIL" 2>/dev/null >> "$TMP" || true
  echo "" >> "$TMP"
done

python3 - "$TMP" <<'PY'
import json, sys, collections
seen={}
for line in open(sys.argv[1]):
    line=line.strip()
    if not line.startswith('['): continue
    try:
        for e in json.loads(line): seen[e['id']]=e
    except Exception: pass
def dom(a):
    a=a or ''; return a.split('@')[-1].lower() if '@' in a else a
g=collections.defaultdict(list)
for e in seen.values():
    f=e.get('from') or {}
    g[(f.get('name') or '', dom(f.get('addr','')))].append((e['date'][:10], e['subject'], e['id']))
print(f"\nUnique billing-type emails: {len(seen)}\n")
for (n,d),items in sorted(g.items(), key=lambda kv:-len(kv[1])):
    items.sort()
    print(f"[{len(items):>2}x] {n[:30]:30} @{d:30} {items[0][0]}..{items[-1][0]}")
    for dt,s,i in items[-2:]:
        print(f"        {dt} id={i} {s[:60]}")
PY
rm -f "$TMP"
echo
echo "Next: read any NEW sender's latest receipt to get the amount:"
echo "  himalaya message read <ID> -f '$FOLDER' | sed -E 's/<[^>]+>//g' | grep -iE '\\\$[0-9]|total|month|year'"
echo "Then update subscriptions.json and run: python3 build_html.py && python3 build_report.py"
