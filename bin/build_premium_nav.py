#!/usr/bin/env python3
"""
GTACarsPH — Premium Navigation Builder  (single source of truth)
Generates the full premium nav component (floating capsule + mobile bar +
drawer + inquire dialog + backdrop + skip link) and swaps it into every page,
replacing the legacy <nav class="navbar"> block.

Path-aware: pages at /cars/, /blog/, /vlogs/, /privacy/, /terms/ get ../ prefixes.
Active state set per page. Reads real inventory.json (featured car) and
published vlogs (latest story) so the nav is data-driven, never fabricated.

Usage:
    python3 bin/build_premium_nav.py            # dry-run (shows what would change)
    python3 bin/build_premium_nav.py --apply    # apply + cache-bump + git commit
    python3 bin/build_premium_nav.py --help
"""
import os, re, sys, json, glob, subprocess, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_V = 13
JS_V  = 8

# ------------------------- helpers -------------------------
def pre_for(path):
    depth = path.count('/')
    return '../' * depth if depth > 0 else ''

def slug_from_path(path):
    base = os.path.basename(path)
    base = re.sub(r'\.html$', '', base)
    if base == 'index':
        base = os.path.basename(os.path.dirname(path)) or 'index'
    return base

def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')

# ------------------------- data -------------------------
def featured_car():
    """Return first available unit from real inventory, or None."""
    try:
        d = json.load(open(os.path.join(ROOT, 'data', 'inventory.json')))
        units = d.get('units', d) if isinstance(d, dict) else d
        for u in units:
            if u.get('status', 'available') == 'available':
                return u
    except Exception:
        return None
    return None

def latest_vlog():
    """Return dict for most recent published vlog slug (from vlogs dir) if any."""
    vdir = os.path.join(ROOT, 'vlogs')
    if not os.path.isdir(vdir):
        return None
    try:
        subs = [s for s in os.listdir(vdir) if os.path.isdir(os.path.join(vdir, s)) and s != '.' ]
        # pick most recent by mtime of its index.html
        best = None; btime = 0
        for s in subs:
            p = os.path.join(vdir, s, 'index.html')
            if os.path.exists(p):
                t = os.path.getmtime(p)
                if t > btime: btime, best = t, s
        if not best: return None
        # find thumb
        img = None
        for cand in ('images/vlogs/%s/thumb.webp' % best, 'images/vlogs/%s/hero.webp' % best):
            if os.path.exists(os.path.join(ROOT, cand)):
                img = '/' + cand; break
        title = best.replace('-', ' ').title()
        dv = {}
        try:
            dv = json.load(open(os.path.join(vdir, best, 'article.json'))) or {}
        except Exception:
            pass
        if dv.get('title'): title = dv['title']
        return {'slug': best, 'img': img, 'title': title}
    except Exception:
        return None

# ------------------------- markup -------------------------
def mega_car_columns(pre, active):
    """Buy a Car mega menu."""
    car = featured_car()
    feat = ''
    if car:
        slug = re.sub(r'[^a-z0-9]+', '-', ('%s %s %s' % (car.get('brand',''), car.get('model',''), car.get('year',''))).lower()).strip('-')
        photo = (car.get('photos') or [''])[0]
        if photo and not photo.startswith('/') and not photo.startswith('http'):
            photo = pre + photo
        name = ('%s %s %s' % (car.get('brand','Ford'), car.get('model',''), car.get('year',''))).strip()
        price = car.get('price') or ''
        feat = '''
        <a class="gt-feature" href="{pre}cars/{slug}.html">
          <img class="gt-feature-img" src="{photo}" alt="{name}" loading="lazy">
          <div class="gt-feature-body">
            <span class="vt">FEATURED VEHICLE</span>
            <span class="gt-feature-title">{name}</span>
            {price_html}
            <span class="avail">&#9679; Available now</span>
            <span class="gt-feature-cta">View Vehicle <i class="fas fa-arrow-right"></i></span>
          </div>
        </a>'''.format(pre=pre, slug=esc(slug), photo=esc(photo), name=esc(name),
                    price_html=('<span class="avail" style="color:var(--gt-blue)">' + esc(price) + '</span>') if price else '')
    else:
        feat = '''
        <div class="gt-feature" style="text-decoration:none;cursor:default">
          <div class="gt-feature-body"><span class="vt">FEATURED VEHICLE</span>
            <span class="gt-feature-title">New arrivals land fast</span><p style="font-size:.8rem;color:var(--gt-muted)">Message us for current units.</p>
            <span class="gt-feature-cta" style="text-decoration:none">View Inventory <i class="fas fa-arrow-right"></i></span>
          </div>
        </div>'''
    return '''<div class="gt-panel" role="menu">
      <div class="gt-mega-wrap">
        <div class="gt-mega-col">
          <div class="gt-mega-head"><i class="fas fa-car"></i> Browse Vehicles</div>
          <ul class="gt-mega-list">
            <li><a href="{0}cars-for-sale.html"><i class="fas fa-car me-1" style="width:16px;color:var(--gt-pink)"></i> All Available Cars</a></li>
'''.format(pre) + f'''            <li><a href="{pre}cars-for-sale.html#newly-arrived"><i class="fas fa-clock me-1" style="width:16px;color:var(--gt-pink)"></i> Newly Arrived</a></li>
            <li><a href="{pre}sold-vehicles.html"><i class="fas fa-tag me-1" style="width:16px;color:var(--gt-pink)"></i> Recently Sold</a></li>
            <li><a href="{pre}gallery.html"><i class="fas fa-images me-1" style="width:16px;color:var(--gt-pink)"></i> Gallery</a></li>
          </ul>
          <div class="gt-mega-head"><i class="fas fa-layer-group"></i> Shop by Model</div>
          <ul class="gt-mega-list">
            <li><a href="{pre}cars/ford-ecosport-2017.html">Ford EcoSport</a></li>
            <li><a href="{pre}cars/ford-territory-titanium-2022.html">Ford Territory</a></li>
            <li><a href="{pre}cars/ford-everest-trend-2015.html">Ford Everest</a></li>
            <li><a href="{pre}cars-for-sale.html">All Ford Models</a></li>
          </ul>
        </div>
        <div class="gt-mega-col">
          <div class="gt-mega-head"><i class="fas fa-handshake"></i> Buying Assistance</div>
          <ul class="gt-mega-list">
            <li><a href="{pre}financing.html"><i class="fas fa-file-invoice me-1" style="width:16px;color:var(--gt-pink)"></i> Financing</a><small>In-house &amp; bank loans</small></li>
            <li><a href="{pre}automotive-guides.html"><i class="fas fa-book me-1" style="width:16px;color:var(--gt-pink)"></i> Buying Guides</a><small>Checklists you can trust</small></li>
            <li><a href="{pre}sold-vehicles.html"><i class="fas fa-truck me-1" style="width:16px;color:var(--gt-pink)"></i> Nationwide Delivery</a><small>Island-wide</small></li>
            <li><a href="{pre}contact.html"><i class="fas fa-calendar-check me-1" style="width:16px;color:var(--gt-pink)"></i> Schedule Test Drive</a></li>
          </ul>
        </div>
        <div class="gt-mega-divider"></div>
        {feat}
      </div>
    </div>'''.format(p=pre, feat=feat)

def mega_sell(pre, active):
    return '''<div class="gt-panel gt-dropdown" role="menu">
      <ul class="gt-dd-list">
        <li><a href="{p}sell-car.html"><span class="gt-ic"><i class="fas fa-car"></i></span><div>Sell Your Car<small>Quick, fair value</small></div></a></li>
        <li><a href="{p}sell-car.html#appraisal"><span class="gt-ic"><i class="fas fa-search-dollar"></i></span><div>Request Cash Offer<small>Appraisal in 24h</small></div></a></li>
        <li><a href="{p}sell-car.html#trade"><span class="gt-ic"><i class="fas fa-exchange-alt"></i></span><div>Trade-In<small>Upgrade your ride</small></div></a></li>
        <li><a href="{p}sell-car.html#how"><span class="gt-ic"><i class="fas fa-list-check"></i></span><div>How It Works<small>3 simple steps</small></div></a></li>
      </ul>
      <a href="{p}sell-car.html#appraisal" class="gt-feature-cta" style="display:block;text-align:center;margin:12px;padding:12px;text-decoration:none">Get an Appraisal</a>
    </div>'''.format(p=pre)

def mega_repair(pre, active):
    return '''<div class="gt-panel" role="menu">
      <div class="gt-mega-wrap">
        <div class="gt-mega-col">
          <div class="gt-mega-head"><i class="fas fa-wrench"></i> Repair by Model</div>
          <ul class="gt-mega-list">
            <li><a href="{p}ford-ecosport-repair.html">EcoSport</a></li>
            <li><a href="{p}ford-fiesta-repair.html">Fiesta</a></li>
            <li><a href="{p}ford-focus-repair.html">Focus</a></li>
            <li><a href="{p}ford-territory-repair.html">Territory</a></li>
            <li><a href="{p}ford-ranger-everest-repair.html">Ranger &amp; Everest</a></li>
          </ul>
        </div>
        <div class="gt-mega-col">
          <div class="gt-mega-head"><i class="fas fa-microchip"></i> Repair Services</div>
          <ul class="gt-mega-list">
            <li><a href="{p}ford-repair.html#diagnostics"><i class="fas fa-stethoscope me-1" style="width:16px;color:var(--gt-pink)"></i> Ford Diagnostics</a></li>
            <li><a href="{p}ford-repair.html#trans"><i class="fas fa-cogs me-1" style="width:16px;color:var(--gt-pink)"></i> Transmission / DPS6</a></li>
            <li><a href="{p}ford-repair.html#engine"><i class="fas fa-tachometer-alt me-1" style="width:16px;color:var(--gt-pink)"></i> Engine Overhaul</a></li>
            <li><a href="{p}ford-repair.html#ecu"><i class="fas fa-microchip me-1" style="width:16px;color:var(--gt-pink)"></i> ECU / ABS / TCM</a></li>
            <li><a href="{p}ford-repair.html#pms"><i class="fas fa-shield-alt me-1" style="width:16px;color:var(--gt-pink)"></i> Preventive Maintenance</a></li>
          </ul>
        </div>
        <div class="gt-mega-divider"></div>
        <div class="gt-mega-media">
          <img src="{p}images/video-focus-pms.webp" alt="Ford repair workshop" loading="lazy">
          <div class="overlay">Independent Ford specialists<br><a href="{p}book-repair.html" style="color:#fff;text-decoration:underline;font-size:.8rem">Book a Repair &rarr;</a></div>
        </div>
      </div>
    </div>'''.format(p=pre)

def mega_explore(pre, active, vlog=None):
    vlog_html = ''
    if vlog and vlog.get('img'):
        vlog_html = '''
        <div class="gt-mega-media">
          <img src="{img}" alt="{title}" loading="lazy">
          <div class="overlay">Latest Story<br><a href="{vlogshref}" style="color:#fff;text-decoration:underline;font-size:.8rem">{title}</a></div>
        </div>'''.format(img=vlog['img'], title=esc(vlog['title']), vlogshref=pre+'vlogs/'+vlog['slug']+'/')
    elif vlog:
        vlog_html = ''
    return '''<div class="gt-panel" role="menu">
      <div class="gt-mega-wrap">
        <div class="gt-mega-col">
          <div class="gt-mega-head"><i class="fas fa-users"></i> Customer Experiences</div>
          <ul class="gt-mega-list">
            <li><a href="{p}happy-customers.html"><i class="fas fa-smile me-1" style="width:16px;color:var(--gt-pink)"></i> Happy Customers</a></li>
            <li><a href="{p}customer-reviews.html"><i class="fas fa-star me-1" style="width:16px;color:var(--gt-pink)"></i> Customer Reviews</a></li>
            <li><a href="{p}sold-vehicles.html"><i class="fas fa-tag me-1" style="width:16px;color:var(--gt-pink)"></i> Sold Vehicles</a></li>
          </ul>
        </div>
        <div class="gt-mega-col">
          <div class="gt-mega-head"><i class="fas fa-newspaper"></i> Vlogs &amp; Stories</div>
          <ul class="gt-mega-list">
            <li><a href="{p}vlogs/"><i class="fas fa-play me-1" style="width:16px;color:var(--gt-pink)"></i> Latest Vlogs</a></li>
            <li><a href="{p}vlogs/"><i class="fas fa-car me-1" style="width:16px;color:var(--gt-pink)"></i> Car Reviews</a></li>
            <li><a href="{p}automotive-guides.html"><i class="fas fa-book me-1" style="width:16px;color:var(--gt-pink)"></i> Automotive Guides</a></li>
          </ul>
          <div class="gt-mega-head"><i class="fas fa-building"></i> About</div>
          <ul class="gt-mega-list">
            <li><a href="{p}about.html">About GTACarsPH</a></li>
            <li><a href="{p}contact.html">Contact &amp; Location</a></li>
          </ul>
        </div>
        <div class="gt-mega-divider"></div>
        {vlog}
      </div>
    </div>'''.format(p=pre, vlog=vlog_html)

def inquire_panel(pre, active):
    return '''
    <div id="gtInquirePanel" class="gt-inquire-panel" role="dialog" aria-label="Inquire now">
      <h3>How can we help?</h3>
      <p class="qi-sub">Choose how you'd like to reach us.</p>
      <ul class="gt-qi-list">
        <li><a href="{p}cars-for-sale.html"><span class="qi-ic"><i class="fas fa-car"></i></span> Buy a Car</a></li>
        <li><a href="{p}ford-repair.html"><span class="qi-ic"><i class="fas fa-wrench"></i></span> Book Ford Repair</a></li>
        <li><a href="{p}sell-car.html"><span class="qi-ic"><i class="fas fa-tag"></i></span> Sell My Car</a></li>
        <li><a href="{p}financing.html"><span class="qi-ic"><i class="fas fa-file-invoice"></i></span> Ask About Financing</a></li>
      </ul>
      <div class="gt-qi-divider"></div>
      <a href="https://m.me/GTACARSPH" target="_blank" rel="noopener" class="gt-qi-call"><i class="fab fa-facebook-messenger"></i> Message GTACarsPH</a>
            <a href="tel:+639606303785" class="gt-qi-call gt-qi-call-navy"><i class="fas fa-phone"></i> Call GTACarsPH</a>
    </div>'''.format(p=pre)

def drawer_html(pre, active, vlog=None):
    """Mobile drawer navigation."""
    return '''
    <div id="gtDrawer" class="gt-drawer" role="dialog" aria-modal="true" aria-label="Mobile menu">
      <div class="gt-drawer-head">
        <a href="{0}index.html" class="logo"><img src="{0}logo.jpg?v=4" alt="GTACarsPH Logo" class="gt-logo-img"></a>
        <button class="gt-drawer-close" data-drawer-close aria-label="Close menu"><i class="fas fa-times"></i></button>
      </div>
      <div class="gt-drawer-body">
        <!-- Buy a Car -->
        <div class="gt-drawer-cat">
          <button class="gt-drawer-cat-btn" aria-haspopup="true"><span class="dc-ic"><i class="fas fa-car"></i></span> Buy a Car <i class="fas fa-chevron-down chev"></i></button>
          <ul class="gt-drawer-sub">
            <li><a href="{0}cars-for-sale.html">All Available Cars<small>Real units, real prices</small></a></li>
            <li><a href="{0}sold-vehicles.html">Recently Sold<small>Delivered vehicles</small></a></li>
            <li><a href="{0}financing.html">Financing<small>Loans made easy</small></a></li>
            <li><a href="{0}automotive-guides.html">Buying Guides<small>Checklists you trust</small></a></li>
          </ul>
        </div>
        <!-- Sell a Car -->
        <div class="gt-drawer-cat">
          <button class="gt-drawer-cat-btn" aria-haspopup="true"><span class="dc-ic"><i class="fas fa-tag"></i></span> Sell a Car <i class="fas fa-chevron-down chev"></i></button>
          <ul class="gt-drawer-sub">
            <li><a href="{0}sell-car.html">Sell Your Car<small>Quick, fair value</small></a></li>
            <li><a href="{0}sell-car.html#appraisal">Request Cash Offer</a></li>
            <li><a href="{0}sell-car.html#trade">Trade-In</a></li>
          </ul>
        </div>
        <!-- Ford Repair -->
        <div class="gt-drawer-cat">
          <button class="gt-drawer-cat-btn" aria-haspopup="true"><span class="dc-ic"><i class="fas fa-wrench"></i></span> Ford Repair <i class="fas fa-chevron-down chev"></i></button>
          <ul class="gt-drawer-sub">
            <li><a href="{0}ford-repair.html">Repair Services<small>A to Z Ford care</small></a></li>
            <li><a href="{0}ford-repair.html#trans">Transmission / DPS6</a></li>
            <li><a href="{0}ford-repair.html#ecu">ECU / ABS / TCM</a></li>
            <li><a href="{0}ford-repair.html#pms">Preventive Maintenance</a></li>
            <li><a href="{0}book-repair.html">Book Ford Repair</a></li>
          </ul>
        </div>
        <!-- Explore -->
        <div class="gt-drawer-cat">
          <button class="gt-drawer-cat-btn" aria-haspopup="true"><span class="dc-ic"><i class="fas fa-compass"></i></span> Explore <i class="fas fa-chevron-down chev"></i></button>
          <ul class="gt-drawer-sub">
            <li><a href="{0}happy-customers.html">Happy Customers<small>Real stories</small></a></li>
            <li><a href="{0}customer-reviews.html">Reviews</a></li>
            <li><a href="{0}sold-vehicles.html">Sold Vehicles</a></li>
            <li><a href="{0}vlogs/">Vlogs &amp; Stories<small>New!</small></a></li>
            <li><a href="{0}about.html">About Us</a></li>
          </ul>
        </div>
        <a href="{0}index.html" class="gt-drawer-simple"><i class="fas fa-home"></i> Home</a>
        <a href="{0}contact.html" class="gt-drawer-cta"><i class="fas fa-comments"></i> Contact Us</a>
      </div>
      <div class="gt-drawer-foot">
        <a href="https://m.me/GTACARSPH" target="_blank" rel="noopener"><i class="fab fa-facebook-messenger"></i> Messenger</a>
        <a href="tel:+639606303785"><i class="fas fa-phone"></i> 0960 630 3785</a>
      </div>
    </div>'''.format(pre)

def nav_html(pre, active):
    """The complete premium navigation block: skip link + desktop capsule +
    mobile bar + inquire panel + drawer + backdrop. Everything is emitted once."""
    car = featured_car(); vlog = latest_vlog()
    ind = f'<span class="gt-item">{""}</span>'  # unused placeholder for structure
    # Desktop capsule
    desktop = f'''
  <!-- ===== PREMIUM FLOATING NAV (shared) ===== -->
  <a class="gt-skip-link" href="#main">Skip to content</a>
  <nav class="gt-nav premium-desktop" aria-label="Main navigation">
    <div class="gt-nav-inner">
      <a href="{pre}index.html" class="gt-logo">
        <img src="{pre}logo.jpg?v=4" alt="GTACarsPH Logo" class="gt-logo-img">
        <span class="gt-logo-text">GTACarsPH<small>BUY · SELL · REPAIR</small></span>
      </a>
      <ul class="gt-links" role="menubar">
        <li class="gt-item">
          <a class="gt-link{(' active') if active=='index' else ''}" href="{pre}index.html">Home</a>
        </li>
        <li class="gt-item">
          <a class="gt-link{(' active') if active in ('cars-for-sale','ford-ecosport-2017','ford-ecosport-new-look-2018','ford-ecosport-new-look-2019','ford-ecosport-new-look-2020','ford-ecosport-titanium-2019','ford-ecosport-trend-2017','ford-everest-trend-2015','ford-fiesta-s-ecoboost-2015','ford-fiesta-sports-2016','ford-focus-2013','ford-focus-s-2016','ford-territory-titanium-2022') else ''}" href="{pre}cars-for-sale.html" aria-haspopup="true">Buy a Car <i class="fas fa-chevron-down chev"></i></a>
          {mega_car_columns(pre, active)}
        </li>
        <li class="gt-item">
          <a class="gt-link{(' active') if active=='sell-car' else ''}" href="{pre}sell-car.html" aria-haspopup="true">Sell a Car <i class="fas fa-chevron-down chev"></i></a>
          {mega_sell(pre, active)}
        </li>
        <li class="gt-item">
          <a class="gt-link{(' active') if active=='ford-repair' else ''}" href="{pre}ford-repair.html" aria-haspopup="true">Ford Repair <i class="fas fa-chevron-down chev"></i></a>
          {mega_repair(pre, active)}
        </li>
        <li class="gt-item">
          <a class="gt-link{(' active') if active in ('happy-customers','customer-reviews','sold-vehicles','automotive-guides','about','vlogs','contact','gallery','faq','financing') else ''}" href="{pre}vlogs/" aria-haspopup="true">Explore <i class="fas fa-chevron-down chev"></i></a>
          {mega_explore(pre, active, vlog)}
        </li>
      </ul>
      <button class="gt-inquire" aria-haspopup="dialog" aria-expanded="false"><i class="fas fa-comments"></i> Inquire Now</button>
    </div>
  </nav>
  <!-- ===== MOBILE BAR ===== -->
  <header class="gt-mobilebar">
    <a href="{pre}index.html" class="gt-logo"><img src="{pre}logo.jpg?v=4" alt="GTACarsPH Logo" class="gt-logo-img"><span class="gt-logo-text">GTACarsPH<small>BUY · SELL · REPAIR</small></span></a>
    <a href="tel:+639606303785" class="gt-mobile-call" aria-label="Call GTACarsPH"><i class="fas fa-phone"></i></a>
    <button class="gt-toggle" data-drawer-open aria-label="Open menu" aria-haspopup="true" aria-controls="gtDrawer"><span></span><span></span><span></span></button>
  </header>
  {inquire_panel(pre, active)}
  {drawer_html(pre, active, vlog)}
  <div id="gtBackdrop" class="gt-backdrop"></div>'''
    return desktop

HEAD_INJECT = '''  <link rel="stylesheet" href="{pre}premium.css?v={cv}">
  <script src="{pre}premium.js?v={jv}" defer></script>
'''

# ------------------------- apply -------------------------
def css_inject_html(pre):
    return '  <link rel="stylesheet" href="{0}premium.css?v={1}">\n  <script src="{0}premium.js?v={2}" defer></script>\n'.format(pre, CSS_V, JS_V)

def targets():
    """All public html pages (skip admin/internal/redirect/noindex pages kept, but we DO include public ones)."""
    pages = []
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, ROOT)
        if f.startswith(os.path.join(ROOT, '.git')): continue
        if rel.startswith('admin'): continue
        if rel in ('test.html', 'banners-preview.html', '404.html'): continue
        # skip noindex meta-refresh redirect stubs (customer-stories, nationwide-delivery, why-buy, privacy, terms legacy)
        try:
            d = open(f, encoding='utf-8', errors='ignore').read()
            if re.search(r'http-equiv="refresh"', d, re.I) and re.search(r'noindex', d, re.I):
                continue
        except Exception:
            pass
        pages.append(rel)
    return sorted(pages)

def build_for(rel):
    pre = pre_for(rel)
    slug = slug_from_path(rel)
    return nav_html(pre, slug)

def main():
    apply = '--apply' in sys.argv
    changes = []
    for rel in targets():
        p = os.path.join(ROOT, rel)
        pre = pre_for(rel)
        d = open(p, encoding='utf-8', errors='ignore').read()
        # ---- idempotent: if premium nav already present, only ensure CSS/JS link ----
        if re.search(r'class="gt-nav', d):
            d2 = d
            if 'premium.css' not in d2:
                d2 = re.sub(r'(</head>)', css_inject_html(pre) + r'\1', d2, count=1, flags=re.S)
            else:
                # ensure premium.js link also present even if css already there
                if 'premium.js' not in d2 and 'premium.js?' not in d2:
                    jsline = '  <script src="{0}premium.js?v={1}" defer></script>\n'.format(pre, JS_V)
                    d2 = re.sub(r'(</head>)', jsline + r'\1', d2, count=1, flags=re.S)
            # ensure #main skip-link target exists (accepted focusable pattern)
            if 'id="main"' not in d2:
                main_anchor = '<div id="main" tabindex="-1" style="position:absolute;width:1px;height:1px;clip-path:inset(50%);overflow:hidden" aria-hidden="true"></div>\n'
                bm = re.search(r'(<body[^>]*>)', d2)
                if bm:
                    d2 = d2[:bm.end()] + '\n' + main_anchor + d2[bm.end():]
                else:
                    d2 = main_anchor + d2
            # ALWAYS refresh CSS/JS cache-bust versions (idempotent pages keep
            # stale ?v= numbers forever otherwise — this is what kept the
            # homepage on premium.js?v=7 / premium.css?v=12 after a bump)
            d2 = re.sub(r'(premium\.css)\?v=\d+', r'\1?v=' + str(CSS_V), d2)
            d2 = re.sub(r'(premium\.js)\?v=\d+', r'\1?v=' + str(JS_V), d2)
            if d2 != d:
                changes.append((rel, 'CSS/JSLINK'))
                if apply: open(p,'w',encoding='utf-8').write(d2)
            else:
                changes.append((rel, 'ok(have nav)'))
            continue
        new_nav = build_for(rel)
        # 1) replace legacy nav block if present
        if re.search(r'<nav[^>]*class="navbar".*?</nav>', d, re.S):
            d2 = re.sub(r'<nav[^>]*class="navbar".*?</nav>', lambda _: new_nav, d, count=1, flags=re.S)
        else:
            # no legacy nav — inject after <body ...>
            m = re.search(r'(<body[^>]*>)', d)
            if not m:
                changes.append((rel, 'SKIP: no body tag')); continue
            d2 = d[:m.end()] + '\n' + new_nav + d[m.end():]
        # 2) inject premium.css + premium.js into <head> (before </head>)
        inj = css_inject_html(pre)
        if 'premium.css' not in d2:
            d2 = re.sub(r'(</head>)', inj + r'\1', d2, count=1, flags=re.S)
        # 3) ensure a focusable #main target exists for the skip link
        if 'id="main"' not in d2:
            # insert an invisible focusable anchor right after <body> open
            main_anchor = '<div id="main" tabindex="-1" style="position:absolute;width:1px;height:1px;clip-path:inset(50%);overflow:hidden" aria-hidden="true"></div>\n'
            body_open = re.search(r'(<body[^>]*>)', d2)
            if body_open:
                d2 = d2[:body_open.end()] + '\n' + main_anchor + d2[body_open.end():]
            else:
                d2 = main_anchor + d2
        if d2 != d:
            changes.append((rel, 'CHANGED'))
            if apply:
                open(p, 'w', encoding='utf-8').write(d2)
        else:
            changes.append((rel, 'same'))
    changed = [c for c in changes if c[1] == 'CHANGED']
    print('Targets scanned:', len(changes))
    print('To change/CHANGED:', len(changed))
    if not apply:
        for rel, st in changed:
            print('  [DRY]', rel)
    else:
        for rel, st in changed:
            print('  [OK]', rel)
        subprocess.run(['git', 'add', '-A', '-C', ROOT], cwd=ROOT)
        subprocess.run(['git', 'commit', '-m', 'feat: premium floating nav + mega menus + drawer sitewide (premium.css premium.js builder)'], cwd=ROOT)
        print('Committed.')

if __name__ == '__main__':
    if '--help' in sys.argv:
        print(__doc__); sys.exit(0)
    main()