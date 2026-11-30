#!/usr/bin/env python3
"""GTACarsPH — GA4 tag injector.
Injects the Google Analytics 4 gtag + lead-tracking snippet right after <head>
into every public HTML page. Idempotent — skips pages that already contain the
Measurement ID. Leaves admin pages untouched.
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GA4_ID = "G-3X4WWVKSN0"

SNIPPET = f'''<!-- Google tag (gtag.js) - GA4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA4_ID}');

  // ---- Lead tracking: tel / messenger / viber / whatsapp / mailto / form ----
  (function () {{
    document.addEventListener('click', function (e) {{
      var a = e.target.closest ? e.target.closest('a[href^="tel:"],a[href*="m.me"],a[href*="viber:"],a[href*="wa.me"],a[href*="mailto:"],a[href*="api.whatsapp.com"]') : null;
      if (!a) return;
      var h = a.getAttribute('href') || '';
      var m;
      if (h.indexOf('tel:') === 0) m = 'call';
      else if (h.indexOf('m.me') > -1 || h.indexOf('messenger') > -1) m = 'messenger';
      else if (h.indexOf('viber') > -1) m = 'viber';
      else if (h.indexOf('wa.me') > -1 || h.indexOf('whatsapp') > -1) m = 'whatsapp';
      else if (h.indexOf('mailto:') === 0) m = 'email';
      else m = 'external';
      gtag('event', 'generate_lead', {{ event_category: 'engagement', event_label: m, value: 1 }});
    }});
    document.addEventListener('submit', function (e) {{
      var f = e.target;
      if (f && f.tagName && f.tagName.toLowerCase() === 'form') {{
        gtag('event', 'generate_lead', {{ event_category: 'form', event_label: 'inquiry', value: 1 }});
      }}
    }});
  }})();
</script>
'''

def inject(content):
    if GA4_ID in content:
        return content, False
    # insert right after the opening <head...>
    m = re.search(r'<head[^>]*>', content, re.I)
    if not m:
        return content, False
    pos = m.end()
    return content[:pos] + "\n" + SNIPPET + content[pos:], True

def main():
    apply = '--apply' in sys.argv
    changed = []
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        if f.startswith(os.path.join(ROOT, '.git')):
            continue
        rel = os.path.relpath(f, ROOT)
        if rel.startswith('admin') or rel.startswith('bin'):
            continue
        if rel in ('test.html', 'banners-preview.html', '404.html'):
            continue
        d = open(f, encoding='utf-8', errors='ignore').read()
        d2, hit = inject(d)
        if hit:
            changed.append(rel)
            if apply:
                open(f, 'w', encoding='utf-8').write(d2)
    print(f"Would inject GA4 into {len(changed)} pages" if not apply else f"Injected GA4 into {len(changed)} pages")
    for c in changed:
        print("  ", c)

if __name__ == '__main__':
    main()