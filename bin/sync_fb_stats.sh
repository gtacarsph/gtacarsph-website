#!/usr/bin/env bash
# sync_fb_stats.sh — Fetch GTACarsPH FB page fan_count + live sold stats, write to data/fb_stats.json
# Safe to run in cron. Reads token from /tmp/fb_token.env (or FB_PAGE_TOKEN env).
# Writes { fans, fordSold, otherSold, fetchedAt } to data/fb_stats.json
# Site's script.js reads this file; if it's stale/absent, falls back to baseline anyway.

set -euo pipefail

ROOT="/var/www/gtacarsph.com"
PAGE_ID="1850387451915595"
DATA_FILE="$ROOT/data/fb_stats.json"
TMP_FILE="$ROOT/data/fb_stats.json.tmp"

# --- Acquire token ---
TOKEN=""
if [[ -f /tmp/fb_token.env ]]; then
  TOKEN=$(grep -E '^FB_PAGE_TOKEN=' /tmp/fb_token.env 2>/dev/null | cut -d= -f2- | tr -d '"' | tr -d "'")
fi
[[ -z "$TOKEN" && -n "${FB_PAGE_TOKEN:-}" ]] && TOKEN="$FB_PAGE_TOKEN"
[[ -z "$TOKEN" ]] && { echo "NO_TOKEN"; exit 0; }   # no token yet — stay silent, keep baseline

# --- Fetch live FB page stats ---
JSON=$(curl -s --max-time 20 \
  "https://graph.facebook.com/v21.0/${PAGE_ID}?fields=id,name,fan_count,followers_count&access_token=${TOKEN}")

FANS=$(echo "$JSON" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('fan_count', d.get('followers_count','')))" 2>/dev/null || echo "")
if [[ -z "$FANS" || ! "$FANS" =~ ^[0-9]+$ ]]; then
  echo "FETCH_FAIL"; exit 0    # token expired / API error — keep baseline, don't clobber
fi

# --- Write combined stats atomically (preserve sold baselines from current file) ---
FORD=$(python3 -c "import json,os; p='$DATA_FILE'; print(json.load(open(p)).get('fordSold',2633) if os.path.exists(p) else 2633)" 2>/dev/null || echo 2633)
OTHER=$(python3 -c "import json,os; p='$DATA_FILE'; print(json.load(open(p)).get('otherSold',877) if os.path.exists(p) else 877)" 2>/dev/null || echo 877)

NOW=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
python3 - "$FANS" "$FORD" "$OTHER" "$NOW" <<'PYEOF'
import sys, json, os
fans, ford, other, now = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
out = {
  "fans": int(fans),
  "fordSold": int(ford),
  "otherSold": int(other),
  "fetchedAt": now
}
p = "/var/www/gtacarsph.com/data/fb_stats.json"
tmp = p + ".tmp"
with open(tmp, "w") as f:
    json.dump(out, f)
os.replace(tmp, p)
print(f"OK fans={int(fans)} ford={ford} other={other}")
PYEOF
