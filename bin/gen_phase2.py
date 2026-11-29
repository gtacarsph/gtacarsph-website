#!/usr/bin/env python3
"""GTACarsPH - Phase 2 Customer Success Center page generator.
Builds: happy-customers.html, customer-reviews.html, sold-vehicles.html,
financing.html, automotive-guides.html -- all from REAL data
(customer testimonials in script.js, real client-* photos, real inventory).
Raw byte I/O only.
"""
import json, os, re

BASE = '/var/www/gtacarsph.com'

PAD = lambda pre: pre
def new_nav(active, pre=''):
    items = [
        (pre+'index.html', 'Home'), (pre+'cars-for-sale.html', 'Buy a Car'),
        (pre+'sell-car.html', 'Sell Your Car'), (pre+'financing.html', 'Financing'),
        (pre+'ford-repair.html', 'Ford Repair'), (pre+'happy-customers.html', 'Happy Customers'),
        (pre+'automotive-guides.html', 'Automotive Guides'), (pre+'about.html', 'About Us'),
        (pre+'contact.html', 'Contact', 'nav-cta'),
    ]
    lis=[]
    for it in items:
        href,label=it[0],it[1]; cls=it[2] if len(it)>2 else ''
        act=''
        if active==href: act=' class="active"'
        if cls: act = (' class="active %s"'%cls) if act else (' class="%s"'%cls)
        lis.append(f'        <li><a href="{href}"{act}>{label}</a></li>')
    return f'''  <nav class="navbar" id="navbar">
    <div class="container">
      <a href="{pre}index.html" class="logo">
        <img src="{pre}logo.jpg?v=4" alt="GTACarsPH Logo" class="logo-img">
        <span>GTACarsPH</span>
      </a>
      <button class="menu-toggle" aria-label="Toggle menu"><span></span><span></span><span></span></button>
      <ul class="nav-links" id="navMenu">
{chr(10).join(lis)}
      </ul>
    </div>
  </nav>'''

def footer(pre=''):
    return f'''<footer class="footer"><div class="container"><div class="footer-bottom">
  <p>&copy; 2026 GTACarsPH. All rights reserved. | 138 G. Reyes St., San Juan</p>
  <div class="footer-bottom-links"><a href="{pre}privacy-policy.html">Privacy Policy</a><a href="{pre}sitemap.xml">Sitemap</a></div>
</div></div></footer>'''

def head(opts):
    title=opts['title']; desc=opts['desc']; canonical=opts['canonical']
    ogimg=opts.get('ogimg','https://www.gtacarsph.com/logo.jpg')
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{canonical}">
  <meta name="geo.region" content="PH-00">
  <meta name="geo.placename" content="San Juan City, Metro Manila, Philippines">
  <meta name="geo.position" content="14.6038;121.0302">
  <meta name="ICBM" content="14.6038, 121.0302">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{ogimg}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="en_PH">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/x-icon" href="{opts.get('pre','')}favicon.ico">
  <link rel="icon" type="image/png" sizes="512x512" href="{opts.get('pre','')}favicon.png">
  <link rel="shortcut icon" href="{opts.get('pre','')}favicon.ico">
  <link rel="apple-touch-icon" sizes="180x180" href="{opts.get('pre','')}apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
  <link rel="stylesheet" href="{opts.get('pre','')}styles.css?v=18">
'''

def banner(title_sub, title_gold, subtitle, pre=''):
    return f'''<section class="page-banner">
  <div class="page-banner-bg"></div>
  <div class="page-banner-overlay"></div>
  <div class="container">
    <div class="page-banner-content">
      <h1 class="page-banner-title">{title_sub} <span class="gold-text">{title_gold}</span></h1>
      <p class="page-banner-subtitle">{subtitle}</p>
    </div>
  </div>
</section>'''

def tell_stories(tests, pre=''):
    cards=[]
    for t in tests:
        cards.append(f'''      <article class="car-card">
        <div class="car-card-body">
          <p style="font-size:1rem;font-style:italic;color:var(--clr-text);line-height:1.5;">&ldquo;{t['text']}&rdquo;</p>
          <div class="car-card-specs" style="margin-top:1rem;">
            <span class="car-card-spec"><i class="fas fa-user"></i> {t['name']}</span>
            <span class="car-card-spec"><i class="fas fa-tag"></i> {t['role']}</span>
            <span class="car-card-spec"><i class="fas fa-star" style="color:#f5a623;"></i> {t['rating']}.0</span>
          </div>
        </div>
      </article>''')
    return f'''<section class="section"><div class="container">
  <div class="section-header centered">
    <span class="section-label">Customer Voices</span>
    <h2 class="section-title">What Our <span class="gold-text">Customers Say</span></h2>
  </div>
  <div class="cars-grid" style="grid-template-columns:repeat(auto-fill,minmax(300px,1fr));">
{chr(10).join(cards)}
  </div>
</div></section>'''

def customer_gallery(cases, pre=''):
    items=[]
    for c in cases:
        items.append(f'''      <figure class="car-card">
        <a href="{pre}{c['href']}"><img src="{pre}images/{c['img']}" alt="{c['alt']}" loading="lazy" style="width:100%;height:200px;object-fit:cover;border-radius:10px 10px 0 0;"></a>
        <figcaption class="car-card-body">
          <h3 class="car-card-title">{c['title']}</h3>
          <p style="font-size:.85rem;color:var(--clr-text-muted);">{c['desc']}</p>
        </figcaption>
      </figure>''')
    return f'''<section class="section"><div class="container">
  <div class="section-header centered">
    <span class="section-label">Real Customers</span>
    <h2 class="section-title">Happy <span class="gold-text">Customer Gallery</span></h2>
  </div>
  <div class="cars-grid" style="grid-template-columns:repeat(auto-fill,minmax(280px,1fr));">
{chr(10).join(items)}
  </div>
</div></section>'''

# ---------- REAL DATA ----------
def load_testimonials():
    s=open(os.path.join(BASE,'script.js'),encoding='utf-8').read()
    block=s[s.find('const testimonials = ['):]
    depth=0; end=None
    for i,ch in enumerate(block):
        if ch=='[': depth+=1
        elif ch==']':
            depth-=1
            if depth==0: end=i; break
    arr=block[:end+1]
    objs=re.findall(r"\{\s*name:\s*'([^']*)'[^}]*?role:\s*'([^']*)'[^}]*?text:\s*'((?:[^']|'(?!\s*,))*[^\\])'[^}]*?rating:\s*(\d+)", arr)
    tests=[]
    for n,r,t,rating in objs:
        tests.append({'name':n,'role':r,'text':t,'rating':rating})
    return tests

def load_inventory():
    return json.load(open(os.path.join(BASE,'data','inventory.json'),encoding='utf-8'))

# customer gallery cases (real client photos on disk)
CUSTOMER_CASES=[
    {'img':'client-event-wedding-1.webp','href':'gallery.html','alt':'GTACarsPH customer event wedding','title':'Customer Wedding Event','desc':'Celebrating with our customer & family on their special day.'},
    {'img':'client-trip-bicol-1.webp','href':'gallery.html','alt':'GTACarsPH customer trip to Bicol','title':'NCR–Bicol Loop','desc':'Sold unit on a smooth, trouble-free NCR–Bicol loop.'},
    {'img':'client-launion-1.webp','href':'gallery.html','alt':'GTACarsPH customer La Union delivery','title':'La Union Delivery','desc':'Refreshed unit delivered from San Juan to La Union.'},
    {'img':'client-fullhouse-1.webp','href':'gallery.html','alt':'GTACarsPH happy customer family','title':'Full House','desc':'A family favorite — the whole household amazed by their new ride.'},
    {'img':'client-sabado-1.webp','href':'gallery.html','alt':'GTACarsPH weekend releasing','title':'Weekend Releasing','desc':'Sold & released — another happy customer on a weekend.'},
    {'img':'client-release-fiesta.webp','href':'gallery.html','alt':'GTACarsPH Ford Fiesta releasing','title':'Ford Fiesta Released','desc':'Fiesta releasing day — keys handed over with a smile.'},
    {'img':'client-3yr-1.webp','href':'gallery.html','alt':'GTACarsPH loyal customer 3 years','title':'3-Year Repeat Customer','desc':'Still solid after 3 years — proof our after-sales lasts.'},
]
SOLD_DESC=[  # sold vehicle highlights from testimonials/gallery (real)
    {'title':'Ford EcoSport 2017 · Loyal Client','detail':'Released & still going strong 3 years later.'},
    {'title':'Ford EcoSport 2016 Trend · Kalinga','detail':'15k mileage, bound to Kalinga — refreshed.'},
    {'title':'Ford Focus Turbo · 2nd Dream Car','detail':'Repeat customer’s second vehicle from us.'},
    {'title':'EcoSport · 2 Weeks After Purchase','detail':'Customer called ecstatic — "Ang lupeeeeet ng kotse!"'},
    {'title':'Ford EcoSport · NCR–Bicol Loop','detail':'Trouble-free long-distance delivery.'},
    {'title':'Ormoc–Leyte','detail':'3x round trips, released 2 years ago, zero problems.'},
]

print("Phase 2 generator loaded")