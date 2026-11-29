#!/usr/bin/env python3
"""GTACarsPH - Generate static, SEO-friendly individual vehicle detail pages
from real data/inventory.json. Raw byte I/O only (no tool round-trip).
Each unit -> /cars/<slug>.html (permanent, indexable URL).
"""
import json, os, re

BASE = '/var/www/gtacarsph.com'
SITE = 'https://www.gtacarsph.com'

def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def load_inventory():
    with open(os.path.join(BASE, 'data', 'inventory.json'), encoding='utf-8') as f:
        return json.load(f)

def new_nav(active, pre=''):
    """Consistent new site navigation. active = filename of the current page.
    pre = path prefix (e.g. '../' for pages inside /cars/)."""
    items = [
        (pre+'index.html', 'Home'), (pre+'cars-for-sale.html', 'Buy a Car'),
        (pre+'sell-car.html', 'Sell Your Car'), (pre+'financing.html', 'Financing'),
        (pre+'ford-repair.html', 'Ford Repair'), (pre+'happy-customers.html', 'Happy Customers'),
        (pre+'automotive-guides.html', 'Automotive Guides'), (pre+'about.html', 'About Us'),
        (pre+'contact.html', 'Contact', 'nav-cta'),
    ]
    lis = []
    for it in items:
        href, label = it[0], it[1]
        cls = it[2] if len(it) > 2 else ''
        act = ' class="active"' if active == href else ''
        if cls:
            act += ' class="%s"' % cls if not act else ' class="active %s"' % cls
        lis.append('        <li><a href="%s"%s>%s</a></li>' % (href, act, label))
    return '''  <nav class="navbar" id="navbar">
    <div class="container">
      <a href="%sindex.html" class="logo">
        <img src="%slogo.jpg?v=4" alt="GTACarsPH Logo" class="logo-img">
        <span>GTACarsPH</span>
      </a>
      <button class="menu-toggle" aria-label="Toggle menu"><span></span><span></span><span></span></button>
      <ul class="nav-links" id="navMenu">
%s
      </ul>
    </div>
  </nav>''' % (pre, pre, '\n'.join(lis))

def footer(pre=''):
    return f'''<footer class="footer"><div class="container"><div class="footer-bottom">
  <p>&copy; 2026 GTACarsPH. All rights reserved. | 138 G. Reyes St., San Juan</p>
  <div class="footer-bottom-links"><a href="{pre}privacy-policy.html">Privacy Policy</a><a href="{pre}sitemap.xml">Sitemap</a></div>
</div></div></footer>'''

def build(u, all_units):
    slug = u.get('slug') or slugify(f"{u.get('brand','')} {u.get('model','')} {u.get('year','')}")
    title = f"{u.get('brand','')} {u.get('model','')} {u.get('year','')} ({u.get('color','')})".strip()
    title_short = f"{u.get('brand','')} {u.get('model','')} {u.get('year','')}".strip()
    photos = u.get('photos', []) or []
    main_photo = (photos[0] if photos else 'images/logo.jpg')
    # resolve relative path inside /cars/ -> ../images/...
    main_abs = main_photo if main_photo.startswith('http') else main_photo
    ogimg = f"{SITE}/{main_abs}" if not main_abs.startswith('http') else main_abs

    status = (u.get('status') or 'available').lower()
    sold = status in ('sold', 'reserved')

    gallery = '\n'.join(
        f'          <img src="../{p}" alt="{title_short} - GTACarsPH" loading="lazy">'
        for p in photos) if photos else f'          <img src="../{main_abs}" alt="{title_short} - GTACarsPH">'

    # specs
    specs = [('Year', u.get('year')), ('Fuel', u.get('fuel')),
             ('Transmission', u.get('transmission')), ('Color', u.get('color'))]
    spec_rows = '\n'.join(
        f'          <div class="car-spec"><strong>{k}:</strong> <span>{v}</span></div>'
        for k, v in specs if v)

    price = f"{int(u['price']):,} PHP" if u.get('price') and not sold else 'Price on request'
    avail_schema = 'OutOfStock' if sold else 'InStock'
    price_val = u.get('price') or 0
    sold_badge = f'<div class="car-status" style="color:#dc2626;font-weight:700;font-size:1.1rem;">{status.title()}</div>' if sold else ''

    notes = u.get('notes', '')
    notes_html = (f'<div class="car-notes"><strong>Vehicle Notes &amp; Preparation:</strong> {notes}</div>'
                  if notes else '')

    # Related available vehicles (same brand, not sold, different from this)
    related = [x for x in all_units if x.get('id') != u.get('id')
               and (x.get('status','available').lower() not in ('sold',))
               and x.get('photos')][:4]
    related_html = ''
    if related:
        cards = []
        for x in related:
            xslug = x.get('slug') or slugify(f"{x.get('brand','')} {x.get('model','')} {x.get('year','')}")
            xp = x.get('photos',[None])[0]
            ximg = f"/{xp}" if xp else '/logo.jpg'
            xprice = (f"{int(x['price']):,} PHP" if x.get('price') else 'Price on request')
            cards.append(
f'''        <div class="car-card">
          <a href="/cars/{xslug}.html"><img src="{ximg}" alt="{x.get('brand','')} {x.get('model','')} {x.get('year','')} - GTACarsPH" loading="lazy"></a>
          <div class="car-card-body">
            <h3><a href="/cars/{xslug}.html">{x.get('brand','')} {x.get('model','')} {x.get('year','')}</a></h3>
            <div class="car-card-price">{xprice}</div>
            <a href="/cars/{xslug}.html" class="btn btn-primary btn-sm">View</a>
          </div>
        </div>''')
        related_html = '''<section class="section related-cars"><div class="container">
  <h2 class="section-title">Related <span class="gold-text">Available Vehicles</span></h2>
  <div class="cars-grid">
%s
  </div>
</div></section>''' % '\n'.join(cards)

    desc = f"Buy {title_short} from GTACarsPH - trusted used Ford dealership & independent Ford specialist in Manila. {u.get('fuel','')} / {u.get('transmission','')}. {price}. Inspection-ready. Call 0960-630-3785."
    if notes:
        desc += f" Notes: {notes}"

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Used {title_short} for Sale | GTACarsPH Used Ford Dealer & Repair Manila</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}/cars/{slug}.html">
<meta property="og:title" content="Used {title_short} for Sale | GTACarsPH">
<meta property="og:description" content="Quality pre-owned {title_short} in Manila. Inspection-ready, financing available. Call 0960-630-3785.">
<meta property="og:image" content="{ogimg}">
<meta property="og:url" content="{SITE}/cars/{slug}.html">
<meta property="og:type" content="product">
<meta property="og:locale" content="en_PH">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
<link rel="stylesheet" href="../styles.css?v=18">
<script type="application/ld+json">
{{
  "@context":"https://schema.org",
  "@type":"Car",
  "name":"{title_short}",
  "brand":"{u.get('brand','') or ''}",
  "model":"{u.get('model','') or ''}",
  "vehicleModelDate":{u.get('year','') or 0},
  "fuelType":"{u.get('fuel','') or ''}",
  "vehicleTransmission":"{u.get('transmission','') or ''}",
  "color":"{u.get('color','') or ''}",
  "image":"{ogimg}",
  "offers":{{"@type":"Offer","priceCurrency":"PHP","price":{price_val},"availability":"https://schema.org/{avail_schema}","itemCondition":"https://schema.org/UsedCondition"}},
  "seller":{{"@type":"AutoDealer","name":"GTACarsPH","url":"{SITE}","telephone":"+63-960-630-3785","address":{{"@type":"PostalAddress","streetAddress":"138 G. Reyes St., Brgy. Balong Bato","addressLocality":"San Juan City","addressRegion":"Metro Manila","postalCode":"1500","addressCountry":"PH"}}}}
}}
</script>
</head>
<body>
{new_nav('cars-for-sale.html', pre='../')}

<section class="page-banner"><div class="container">
  <h1>Used {title_short} for Sale</h1>
  <p>GTACarsPH - Trusted Used Ford Dealer &amp; Independent Ford Specialist in Manila</p>
</div></section>

<section class="section"><div class="container">
  <div class="car-detail-grid" style="display:grid;grid-template-columns:1.4fr 1fr;gap:2rem;">
    <div class="car-gallery" style="display:grid;gap:.75rem;">
{gallery}
    </div>
    <div>
      <div class="car-card-price" style="font-size:1.8rem;">{price}</div>
      {sold_badge}
      <div class="car-specs" style="display:grid;gap:.4rem;margin:1rem 0;">
{spec_rows}
      </div>
      {notes_html}
      <div class="car-card-actions" style="display:flex;gap:.75rem;flex-wrap:wrap;margin:1rem 0;">
        <a href="https://m.me/GTACARSPH?ref=car-{u.get('id','')}" target="_blank" class="btn btn-primary"><i class="fab fa-facebook-messenger"></i> Inquire</a>
        <a href="tel:+639****3785" class="btn btn-secondary"><i class="fas fa-phone"></i> Call 0960-630-3785</a>
      </div>
      <div class="car-card-actions" style="display:flex;gap:.75rem;flex-wrap:wrap;">
        <a href="../financing.html" class="btn btn-outline-gold btn-sm"><i class="fas fa-calculator"></i> Financing</a>
        <a href="../sell-car.html#trade-in" class="btn btn-outline-gold btn-sm"><i class="fas fa-arrow-right-arrow-left"></i> Trade-In</a>
      </div>
      <div style="margin-top:1.5rem;background:var(--bg-secondary);padding:1rem;border-radius:10px;">
        <strong>Vehicle Inspection &amp; Preparation:</strong>
        <p style="font-size:.85rem;margin-top:.5rem;">Every GTACarsPH vehicle undergoes our pre-sale diagnostic inspection (OBD scan, transmission &amp; engine check) in our independent Ford workshop before release. Known condition is disclosed honestly.</p>
      </div>
    </div>
  </div>

  <div class="loan-estimate" style="margin-top:2rem;background:#fff;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,.08);padding:1.5rem;">
    <h2 class="section-title">Loan <span class="gold-text">Estimate</span></h2>
    <p style="font-size:.8rem;color:#888;">Estimate only - final terms come from the bank or financing partner.</p>
    <form id="calcForm" class="filter-bar" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:.75rem;" onsubmit="return false;">
      <div class="filter-group"><label>Vehicle Price (P)</label><input type="number" id="calcPrice" class="filter-input" value="{price_val}"></div>
      <div class="filter-group"><label>Down Payment (%)</label><input type="number" id="calcDown" value="20" min="0" max="100"></div>
      <div class="filter-group"><label>Term (months)</label><select id="calcTerm"><option>12</option><option>24</option><option selected>36</option><option>48</option><option>60</option></select></div>
      <div class="filter-group"><label>Interest Rate (annual)</label><input type="number" id="calcRate" value="0.08" step="0.01"></div>
    </form>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:1rem;margin-top:1rem;">
      <div><div style="color:#888;font-size:.8rem;">Monthly</div><div id="calcMonthly" style="font-size:1.5rem;font-weight:700;color:var(--blue);">P0</div></div>
      <div><div style="color:#888;font-size:.8rem;">Down Payment</div><div id="calcDownResult">P0</div></div>
      <div><div style="color:#888;font-size:.8rem;">Loan Amount</div><div id="calcLoanAmount">P0</div></div>
      <div><div style="color:#888;font-size:.8rem;">Total Payout</div><div id="calcTotalPayment">P0</div></div>
    </div>
  </div>
</div></section>

{related_html}

{footer(pre='../')}

<script src="../script.js?v=18"></script>
<div class="sticky-action-bar">
  <a href="tel:+639****3785" class="sticky-action sticky-call" data-tracking="call"><i class="fas fa-phone"></i><span>Call</span></a>
  <a href="https://m.me/GTACARSPH" target="_blank" class="sticky-action sticky-msg" data-tracking="messenger"><i class="fab fa-facebook-messenger"></i><span>Messenger</span></a>
  <a href="viber://chat?number=%2B639606303785" class="sticky-action sticky-viber" data-tracking="viber"><i class="fab fa-viber"></i><span>Viber</span></a>
</div>
</body>
</html>'''
    return slug, html

def main():
    data = load_inventory()
    units = data.get('units', [])
    cars_dir = os.path.join(BASE, 'cars')
    os.makedirs(cars_dir, exist_ok=True)
    written = []
    for u in units:
        slug, html = build(u, units)
        out = os.path.join(cars_dir, slug + '.html')
        with open(out, 'w', encoding='utf-8') as f:
            f.write(html)
        written.append(slug)
    # also write an inventory index of generated slugs (for sitemap)
    manifest = os.path.join(cars_dir, '_manifest.json')
    with open(manifest, 'w', encoding='utf-8') as f:
        json.dump({'generated': written, 'count': len(written)}, f)
    print('WROTE', len(written), 'car pages:')
    for s in written:
        print('  /cars/%s.html' % s)

if __name__ == '__main__':
    main()