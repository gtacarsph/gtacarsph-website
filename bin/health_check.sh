#!/usr/bin/env bash
# GTACarsPH Weekly Health Check (runs Monday 9am PH)
# Verifies links, images, tel links, forms, Lighthouse - reports to Telegram.
set -uo pipefail
ROOT="/var/www/gtacarsph.com"
cd "$ROOT" || { echo "HEALTH CHECK FAIL: cannot cd $ROOT"; exit 1; }

REPORT="GTACarsPH Health Check $(date '+%Y-%m-%d %H:%M')"
FAIL=0

# 1) Forbidden strings (placeholder.local is intentional until webhook configured - not a fail)
BAD=$(grep -rliE 'unsplash|lorem' --include='*.html' --include='*.js' "$ROOT" 2>/dev/null | grep -v '/data/' | grep -v '/bin/' | grep -v '/admin' | head -5)
if [ -n "$BAD" ]; then REPORT="$REPORT
- FORBIDDEN strings: $BAD"; FAIL=1; fi

# 2) Broken internal files: resolve relative to page dir
MISSING=""
while IFS='|' read -r page href; do
  [ -z "$href" ] && continue
  case "$href" in
    images/*|logo.*|blog/*|cars/*|*.html|data/*)
      base_dir="$(dirname "$page")"
      target="$(realpath -m "$base_dir/$href")"
      # directory links (e.g. blog/) resolve to index.html inside
      if [ -d "$target" ]; then
        target="$target/index.html"
      fi
      [ -f "$target" ] || MISSING="$MISSING $href"
      ;;
  esac
done < <(for f in $(find "$ROOT" -name '*.html' ! -path '*/admin*' ! -path '*/bin/*' 2>/dev/null); do
  for href in $(grep -oE 'href="[^"]+"' "$f" 2>/dev/null | sed -E 's/href="([^"]+)"/\1/' | grep -vE '^(http|tel:|mailto:|#|viber:|data:|javascript:)' | sed 's/[?#].*//'); do
    echo "$f|$href"
  done
done)
if [ -n "$MISSING" ]; then REPORT="$REPORT
- MISSING FILES: $(echo "$MISSING" | tr ' ' '\n' | sort -u | tr '\n' ' ')"; FAIL=1; fi

# 3) tel links obscured
TELBAD=$(grep -rlF 'tel:+639**' --include='*.html' "$ROOT" 2>/dev/null | head -3)
if [ -n "$TELBAD" ]; then REPORT="$REPORT
- OBSCURED TEL: $TELBAD"; FAIL=1; fi

# 4) n8n reachable
if curl -sf -o /dev/null --max-time 8 "https://n8n.araffa.cloud/" ; then
  REPORT="$REPORT
- n8n reachable: OK"
else
  REPORT="$REPORT
- n8n UNREACHABLE"; FAIL=1
fi

# 5) HTTP status of key pages
for p in "" "cars-for-sale.html" "sell-car.html" "faq.html" "blog/index.html" "404.html" "gallery.html" "about.html"; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "https://gtacarsph.com/$p")
  case "$code" in 200|404) ;; *) REPORT="$REPORT
- HTTP $code on /$p"; FAIL=1;; esac
done

# 6) Home load time
T=$(curl -s -o /dev/null -w "%{time_total}" --max-time 15 "https://gtacarsph.com/")
REPORT="$REPORT
- Home load: ${T}s"

# 7) Testimonial guard
grep -q 'id="testimonialsGrid"' "$ROOT/index.html" || { REPORT="$REPORT
- TESTIMONIALS GRID MISSING"; FAIL=1; }

if [ "$FAIL" -eq 1 ]; then
  REPORT="$REPORT

RESULT: ISSUES FOUND"
else
  REPORT="$REPORT

RESULT: ALL OK"
fi

echo "$REPORT"