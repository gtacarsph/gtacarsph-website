#!/usr/bin/env python3
"""GTACarsPH - Generate a static car detail page from /data/inventory.json unit.
Usage: python3 bin/generate_car_page.py <unit_id>
Creates /cars/<slug>.html with gallery, specs, inquire/call, loan estimate, schema.
"""
import json, sys, os, re

BASE = '/var/www/gtacarsph.com'
base_url = 'https://www.gtacarsph.com'

def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def load_inventory():
    with open(os.path.join(BASE, 'data', 'inventory.json'), encoding='utf-8') as f:
        return json.load(f)

def find_unit(data, target):
    for u in data.get('units', []):
        if str(u.get('id')) == str(target):
            return u
    return None

def build(u):
    slug = u.get('slug') or slugify(f"{u.get('brand','')} {u.get('model','')} {u.get('year','')}")
    title = f"{u.get('brand','')} {u.get('model','')} {u.get('year','')}".strip()
    photos = u.get('photos', []) or []
    main_photo = photos[0] if photos else 'images/logo.jpg'
    gallery = ''
    if photos:
        gallery = '\n'.join(
            f'  <img src="{p}" alt="{title} photo" loading="lazy">' for p in photos)
    else:
        gallery = f'  <img src="{main_photo}" alt="{title}">'

    specs = [
        ('Year', u.get('year')),
        ('Mileage', f"{int(u['km']):,} km" if u.get('km') else None),
        ('Fuel', u.get('fuel')),
        ('Transmission', u.get('transmission')),
    ]
    spec_rows = '\n'.join(
        f'      <div class="car-spec"><strong>{k}:</strong> <span>{v}</span></div>'
        for k, v in specs if v)

    price = f"{int(u['price']):,} PHP" if u.get('price') and u.get('status') != 'sold' else 'Price on request'
    availability = 'OutOfStock' if u.get('status') == 'sold' else 'InStock'
    sold_badge = f'<div class="car-status" style="color:#dc2626;font-weight:700;">{str(u.get("status")).title()}</div>' if u.get('status') == 'sold' else ''

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} | GTACarsPH - Used Car for Sale San Juan</title>
<meta name="description" content="Buy {title} from GTACarsPH San Juan. {u.get('fuel','')} / {u.get('transmission','')}. {price}. Financing available. Call 0960-630-3785 or message us.">
<link rel="canonical" href="{base_url}/cars/{slug}.html">
<meta property="og:title" content="{title} | GTACarsPH">
<meta property="og:description" content="Quality pre-owned {title} in San Juan. Financing available.">
<meta property="og:image" content="{base_url}/{main_photo}">
<meta property="og:url" content="{base_url}/cars/{slug}.html">
<meta property="og:type" content="product">
<meta property="og:locale" content="en_PH">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
<link rel="stylesheet" href="../styles.css?v=7">
<script type="application/ld+json">
{{
  "@context":"https://schema.org",
  "@type":"Car",
  "name":"{title}",
  "brand":"{u.get('brand','') or ''}",
  "model":"{u.get('model','') or ''}",
  "vehicleModelDate":{u.get('year','') or 0},
  "fuelType":"{u.get('fuel','') or ''}",
  "vehicleTransmission":"{u.get('transmission','') or ''}",
  "mileageFromOdometer":{{"@type":"QuantitativeValue","value":{u.get('km') or 0},"unitCode":"KMT"}},
  "image":"{base_url}/{main_photo}",
  "offers":{{"@type":"Offer","priceCurrency":"PHP","price":{u.get('price') or 0},"availability":"https://schema.org/{availability}","itemCondition":"https://schema.org/UsedCondition"}},
  "seller":{{"@type":"AutoDealer","name":"GTACarsPH","url":"{base_url}","telephone":"+63-960-630-3785","address":{{"@type":"PostalAddress","streetAddress":"138 G. Reyes St., Brgy. Balong Bato","addressLocality":"San Juan City","addressRegion":"Metro Manila","postalCode":"1500","addressCountry":"PH"}}}}
}}
</script>
</head>
<body>
<nav class="navbar" id="navbar"><div class="container">
  <a href="../index.html" class="logo"><img src="../logo.jpg?v=3" alt="GTACarsPH Logo" class="logo-img"><span>GTACarsPH</span></a>
  <button class="menu-toggle" aria-label="Toggle menu"><span></span><span></span><span></span></button>
  <ul class="nav-links" id="navMenu">
    <li><a href="../index.html">Home</a></li>
    <li><a href="../cars-for-sale.html" class="active">Buy Cars</a></li>
    <li><a href="../sell-car.html">Sell Your Car</a></li>
    <li><a href="../services.html">Services</a></li>
    <li><a href="../gallery.html">Gallery</a></li>
    <li><a href="../about.html">About</a></li>
    <li><a href="../contact.html" class="nav-cta">Contact Us</a></li>
  </ul>
</div></nav>

<section class="page-banner"><div class="container">
  <h1>{title}</h1>
  <p>GTACarsPH - San Juan, Metro Manila</p>
</div></section>

<section class="section"><div class="container">
  <div class="car-detail-grid" style="display:grid;grid-template-columns:1.4fr 1fr;gap:2rem;">
    <div class="car-gallery" style="display:grid;gap:.75rem;">
      {gallery}
    </div>
    <div>
      {price_html(u)}
      {sold_badge}
      <div class="car-specs" style="display:grid;gap:.4rem;margin:1rem 0;">
{spec_rows}
      </div>
      {notes_html(u)}
      <div class="car-card-actions" style="display:flex;gap:.75rem;flex-wrap:wrap;">
        <a href="https://m.me/GTACARSPH?ref=car-{u.get('id','')}" target="_blank" class="btn btn-primary"><i class="fab fa-facebook-messenger"></i> Inquire</a>
        <a href="tel:+639606303785" class="btn btn-secondary"><i class="fas fa-phone"></i> Call</a>
      </div>
    </div>
  </div>

  <div class="loan-estimate" style="margin-top:2rem;background:#fff;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,.08);padding:1.5rem;">
    <h2 class="section-title">Loan <span class="gold-text">Estimate</span></h2>
    <p style="font-size:.8rem;color:#888;">Estimate only - final terms come from the bank or financing partner.</p>
    <form id="calcForm" class="filter-bar" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:.75rem;">
      <div class="filter-group"><label>Vehicle Price (P)</label><input type="number" id="calcPrice" class="filter-input" value="{u.get('price') or 0}"></div>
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

<footer class="footer"><div class="container"><div class="footer-bottom">
  <p>&copy; 2026 GTACarsPH. All rights reserved. | 138 G. Reyes St., San Juan</p>
  <div class="footer-bottom-links"><a href="../privacy-policy.html">Privacy Policy</a><a href="../sitemap.xml">Sitemap</a></div>
</div></div></footer>

<script src="../script.js?v=7"></script>
<div class="sticky-action-bar">
  <a href="tel:+639606303785" class="sticky-action sticky-call" data-tracking="call"><i class="fas fa-phone"></i><span>Call</span></a>
  <a href="https://m.me/GTACARSPH" target="_blank" class="sticky-action sticky-msg" data-tracking="messenger"><i class="fab fa-facebook-messenger"></i><span>Messenger</span></a>
  <a href="viber://chat?number=%2B639606303785" class="sticky-action sticky-viber" data-tracking="viber"><i class="fab fa-viber"></i><span>Viber</span></a>
</div>
</body>
</html>'''
    return slug, html

def price_html(u):
    if u.get('status') == 'sold':
        return '<div class="car-card-price sold">SOLD</div>'
    p = u.get('price')
    return f'<div class="car-card-price">P{int(p):,}</div>' if p else '<div class="car-card-price">Price on request</div>'

def notes_html(u):
    n = u.get('notes')
    return f'<div style="background:var(--bg-secondary);padding:1rem;border-radius:8px;margin:1rem 0;"><strong>Notes:</strong> {n}</div>' if n else ''

def main():
    if len(sys.argv) < 2:
        print("Usage: generate_car_page.py <unit_id>")
        sys.exit(1)
    data = load_inventory()
    u = find_unit(data, sys.argv[1])
    if not u:
        print("Unit not found in inventory.json")
        sys.exit(1)
    slug, html = build(u)
    os.makedirs(os.path.join(BASE, 'cars'), exist_ok=True)
    out = os.path.join(BASE, 'cars', slug + '.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Wrote", os.path.relpath(out, BASE))

if __name__ == '__main__':
    main()