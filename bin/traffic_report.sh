#!/bin/bash
# GTACarsPH — Daily Traffic Report from nginx access logs → delivered to Telegram
# Reads /var/log/nginx/*.log (needs sudo www-data read), summarizes human vs bot.
# Silent on no-data; prints report when a recent log exists.
LOG=/var/log/nginx/access.log
ALTLOG=/var/log/nginx/access.log.1

# Pick the freshest readable log (today's if it has data, else yesterday's)
for cand in "$LOG" "$ALTLOG"; do
  n=$(sudo -n cat "$cand" 2>/dev/null | wc -l)
  if [ "$n" -gt 5 ]; then TARGET="$cand"; REQS="$n"; break; fi
done

[ -z "$TARGET" ] && exit 0   # silent: nothing to report

DATA=$(sudo -n cat "$TARGET" 2>/dev/null)

TOTAL=$(echo "$DATA" | wc -l)
UIP=$(echo "$DATA" | grep -oE '^[0-9.]+' | sort -u | wc -l)
HUMAN=$(echo "$DATA" | grep "Mozilla" | grep -ivE "bot|crawl|spider|Ahrefs|Semrush|MJ12|Yandex|python|curl" | wc -l)
HUMAN_IP=$(echo "$DATA" | grep "Mozilla" | grep -ivE "bot|crawl|spider|Ahrefs|Semrush|MJ12|python|curl" | grep -oE '^[0-9.]+' | sort -u | wc -l)
HOMEHIT=$(echo "$DATA" | grep "Mozilla" | grep -ivE "bot|crawl|spider|Ahrefs|Semrush|MJ12|python|curl" | grep -cE '"GET / HTTP')
GOOG=$(echo "$DATA" | grep -c "Googlebot")
AHREF=$(echo "$DATA" | grep -c "AhrefsBot")
BING=$(echo "$DATA" | grep -c "bingbot")

# Fake/security probe 404s (exclude real page 404s)
SEC=$(echo "$DATA" | grep -E '" 404 ' | grep -cE 'xmlrpc|graphql|/sse|/mcp|api/config|proc/self|well-known/traffic')

# Top 5 real pages
TOP=$(echo "$DATA" | grep "Mozilla" | grep -ivE "bot|crawl|spider" | grep -oE '"GET /[^ ?]*' | sed 's/"GET //' | grep -vE '\.(css|js|png|jpg|webp|ico|svg|woff|map)$' | grep -viE 'sitemap|robots|\.log|favicon' | sort | uniq -c | sort -rn | head -5)

DATE=$(echo "$DATA" | grep -oE '\[[0-9]{2}/[A-Za-z]{3}/[0-9]{4}' | head -1)

echo "🕵️ *GTACarsPH — Daily Traffic Report* (${DATE:-last-24h})"
echo ""
echo "📈 *Requests:* $TOTAL · *Unique IPs:* $UIP"
echo "🙂 *Human browser activity:* $HUMAN req / $HUMAN_IP device-IP (hindi bot)"
echo "🏠 Homepage opened: ${HOMEHIT}x"
echo ""
echo "🤖 *Search engines crawling:* Google ${GOOG} · Ahrefs ${AHREF} · Bing ${BING}"
echo ""
if [ -n "$SEC" ] && [ "$SEC" -gt 0 ]; then
  echo "🛡️ *Security probes (404):* ~$SEC (xmlrpc/graphql/mcp) — normal, monitor"
  echo ""
fi
echo "🔥 *Top pages:*"
echo "$TOP" | sed 's/^/  /'
echo ""
echo "⚠️ Exact unique humans ay wala sa GA4. Ito ay activity estimate galing sa server logs."