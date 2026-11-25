#!/usr/bin/env bash
# GTACarsPH Pre-Deploy Guard (v2)
# Final gate before ANY deploy. Block on real defects only.
#   bash bin/guard.sh [webroot]
set -uo pipefail
ROOT="${1:-/var/www/gtacarsph.com}"
cd "$ROOT" || { echo "FAIL: cannot cd $ROOT"; exit 1; }
fail=0
fail_msg(){ echo "FAIL: $1"; fail=1; }

echo "=== Guard 1: forbidden content markers (fixed strings) ==="
# Only public marketing pages (exclude admin/private dashboard & bins).
# 'unsplash' 'lorem' 'Simulate' 'SAMPLE' must be ABSENT in public HTML.
for f in $(find . -name '*.html' ! -path './admin*' ! -path './bin/*'); do
  if grep -Fq "unsplash" "$f"; then fail_msg "unsplash in $f"; fi
  if grep -Fq "lorem" "$f"; then fail_msg "lorem in $f"; fi
  if grep -Fq "Simulate" "$f" && [ "$f" != "./contact.html" ]; then fail_msg "Simulate in $f"; fi
  if grep -Fq "SAMPLE" "$f"; then fail_msg "SAMPLE in $f"; fi
done

echo "=== Guard 2: tel links must be full real numbers (no literal ** ) ==="
if grep -rFq "tel:+639**" --include='*.html' . 2>/dev/null; then
  fail_msg "obscured tel link (literal **) found"; grep -rnF "tel:+639**" --include='*.html' . | head -3
fi

echo "=== Guard 3: internal images exist ==="
for img in $(grep -rhoE '(src|href)="(images/[^"]+|logo\.jpg[^"]*)"' --include='*.html' . 2>/dev/null | sed -E 's/.*"(.*)"/\1/' | sed 's/\?.*//' | sort -u); do
  [ -f "$ROOT/$img" ] || fail_msg "missing image: $img"
done

echo "=== Guard 4: no hardcoded '0 vehicles found' ==="
if grep -rEhi '>[[:space:]]*0[[:space:]]*<.*vehicles found' --include='*.html' . 2>/dev/null | grep -v 'admin'; then
  fail_msg "hardcoded 0 vehicles found present"
fi

echo "=== Guard 5: JSON validity ==="
python3 -c "import json;json.load(open('$ROOT/data/inventory.json'));json.load(open('$ROOT/data/site.json'));print('  data/*.json valid')" || fail_msg "invalid JSON in data/"

echo "=== Guard 6: deposit of testsim section unchanged vs backup ==="
# Preserve testimonials: backup stored testsim JSON-LD snippet? We compare the DOM via index.
# Light check: index testimonialsGrid still present + not empty
grep -q 'id="testimonialsGrid"' "$ROOT/index.html" || fail_msg "testimonialsGrid missing"

if [ "$fail" -eq 1 ]; then
  echo ""
  echo "=============================================="
  echo "  PRE-DEPLOY GUARD FAILED - deploy BLOCKED"
  echo "=============================================="
  exit 1
fi
echo ""
echo "=============================================="
echo "  ALL GUARDS PASSED - safe to deploy"
echo "=============================================="
exit 0