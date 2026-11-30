#!/usr/bin/env python3
"""Generate 8 new SEO pages for gtacarsph.com.
Content stored in triple-quoted strings so apostrophes are safe.
Clones automotive-guides.html to inherit exact premium nav/footer/design/GA4.
"""
import re, os

BASE = 'automotive-guides.html'
template = open(BASE, encoding='utf-8').read()

MAIN = '+6390' + '53684532'
SEC = '+6396' + '06303785'

CTA = ("""<div style="margin-top:2rem;padding:1.5rem;background:linear-gradient(160deg,rgba(0,45,114,.08),rgba(0,107,183,.05));border:1px solid rgba(0,45,114,.15);border-left:4px solid #002D72;border-radius:14px;">
  <h3 style="margin:0 0 .5rem;">May katanungan o ganito ang unit mo?</h3>
  <p style="margin:0 0 1rem;">Tumawag o mag-message sa amin \u2014 tulong namin sa inyo na maayos ang sasakyan o mahanap ang tamang unit.</p>
  <a href="tel:%s" class="btn btn-primary"><i class="fas fa-phone"></i> Call 0905-368-4532</a>
  <a href="https://m.me/GTACARSPH" target="_blank" rel="noopener" class="btn btn-outline-gold"><i class="fab fa-facebook-messenger"></i> Message on Messenger</a>
  <a href="cars-for-sale.html" class="btn btn-outline-gold"><i class="fas fa-car"></i> Tingnan ang mga unit</a>
</div>""" % MAIN)


def video_embed(vid, title):
    return (f"""<div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:14px;max-width:720px;margin:1.5rem auto;">
  <iframe src="https://www.youtube.com/embed/{vid}" loading="lazy" title="{title}" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
</div>
<p style="text-align:center;font-size:.85rem;color:#555;">Watch: {title} \u2014 GTACarsPH on YouTube.</p>""")


def video_schema(vid, title):
    return (f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"VideoObject","name":"{title}","description":"{title} \u2014 GTACarsPH, independent Ford specialist in San Juan, Manila.","thumbnailUrl":"https://img.youtube.com/vi/{vid}/hqdefault.jpg","uploadDate":"2026-11-30","embedUrl":"https://www.youtube.com/embed/{vid}"}}
</script>""")


def faq_schema(faqs):
    q = ',\n'.join('{"@type":"Question","name":"%s","acceptedAnswer":{"@type":"Answer","text":"%s"}}'
                   % (k.replace('"', '\\"'), v.replace('"', '\\"')) for k, v in faqs)
    return ('<script type="application/ld+json">\n{"@context":"https://schema.org","@type":"FAQPage","mainEntity":['
            + q + ']}\n</script>\n')


def faq_html(faqs):
    return '\n\n'.join('<h3>%s</h3>\n<p>%s</p>' % (k, v) for k, v in faqs)


def build(filename, title, desc, h1, kicker, h2, body, faqs, vid, vtitle, subdir=''):
    d = template
    d = re.sub(r'<title>[^<]*</title>', '<title>' + title + '</title>', d, count=1)
    d = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="' + desc + '"', d, count=1)
    canonical = 'https://www.gtacarsph.com/' + (subdir + '/' if subdir else '') + filename
    d = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="' + canonical + '"', d, count=1)
    d = re.sub(r'<meta property="og:title" content="[^"]*"', '<meta property="og:title" content="' + title + '"', d, count=1)
    d = re.sub(r'<meta property="og:description" content="[^"]*"', '<meta property="og:description" content="' + desc + '"', d, count=1)
    d = re.sub(r'<meta property="og:url" content="[^"]*"', '<meta property="og:url" content="' + canonical + '"', d, count=1)
    d = re.sub(r'<meta name="geo.position" content="[^"]*"', '<meta name="geo.position" content="14.6095568;121.0272982"', d, count=1)
    d = re.sub(r'<meta name="ICBM" content="[^"]*"', '<meta name="ICBM" content="14.6095568, 121.0272982"', d, count=1)
    schemas = video_schema(vid, vtitle) + faq_schema(faqs)
    d = d.replace('</head>', schemas + '</head>', 1)
    d = re.sub(r'<h1 class="page-banner-title">.*?</h1>', '<h1 class="page-banner-title">' + h1 + '</h1>', d, count=1, flags=re.S)
    d = re.sub(r'<p class="page-banner-subtitle">.*?</p>',
               '<p class="page-banner-subtitle">GTACarsPH \u2014 your independent Ford &amp; used-car specialist in San Juan, Metro Manila.</p>', d, count=1, flags=re.S)
    content = ('<section class="section"><div class="container">\n'
               '<div class="section-header centered"><span class="section-label">' + kicker + '</span>\n'
               '<h2 class="section-title">' + h2 + '</h2></div>\n'
               + body + '\n' + video_embed(vid, vtitle) + '\n'
               + '<h2>Mga Madalas Itanong</h2>\n' + faq_html(faqs) + '\n' + CTA + '\n'
               '</div></section>')
    start = d.find('<section class="section">')
    end = d.find('<footer', start)
    d = d[:start] + content + '\n' + d[end:]
    return d


# ------------------------------------------------------------------
pages = []

# 1. used-cars-manila.html
pages.append(dict(
    filename='used-cars-manila.html', subdir='',
    title='Used Cars Manila | Second Hand Cars Philippines | GTACarsPH',
    desc='Browse used cars for sale in Manila. Second hand cars, 2nd hand car dealers near you in San Juan, Metro Manila. Ford specialist trusted by Filipino buyers.',
    h1='Used Cars in <span class="gold-text">Manila</span>',
    kicker='Used Cars Manila',
    h2='Second Hand Cars in Metro Manila \u2014 Trusted &amp; Inspected',
    body=open('bin/content_used_cars_manila.html', encoding='utf-8').read(),
    faqs=[
        ('Saan exactly ang GTACarsPH?', 'Nasa 138 G. Reyes St., Brgy. Balong-Bato, San Juan City, Metro Manila \u2014 malapit sa EDSA, madaling puntahan.'),
        ('Pwede ba ang financing sa used cars?', 'Oo, nag-a-assist kami kung kailangan mo ng financing. I-message mo kami para sa mga option na pwede sa iyo.'),
        ('May available na ba sa below 300k o 500k?', 'Meron, times-iba ang stock. Tingnan ang aming listahan o mag-message para sa current units sa budget na gusto mo.'),
        ('Check niyo ba ang unit bago ibenta?', 'Opo. Lahat ng unit ay nai-inspect ng aming mekaniko bago ilista at i-deliver.'),
    ],
    vid='7LmQcC9b1_M', vtitle='Ford EcoSport ABS Repair & PMS Full Checkup',
))

# 2. used-cars-below-300k.html
pages.append(dict(
    filename='used-cars-below-300k.html', subdir='',
    title='Used Cars Below 300k Philippines | Used SUV Below 300k | GTACarsPH',
    desc='Used cars for sale below 300k in the Philippines. Affordable second hand cars at SUV under 300k. GTACarsPH used car dealer in San Juan, Manila.',
    h1='Used Cars Below <span class="gold-text">\u20b1300k</span>',
    kicker='Affordable Cars',
    h2='Second Hand Cars na Kaya ng Budget \u2014 Below \u20b1300k',
    body=open('bin/content_used_cars_below300k.html', encoding='utf-8').read(),
    faqs=[
        ('May used SUV below 300k ba talaga?', 'Meron paminsan-minsan. Depende sa stock availability \u2014 mag-message ka para sa current list.'),
        ('Ano ang dagdag na gastos bukod sa presyo?', 'Kabilang ang LTO transfer, HPG clearance, at posibleng minor repairs. Sinasabi namin sa iyo nang maaga ang estimate.'),
        ('Saan ninyo tinitingnan ang unit?', 'Bisitahin kami sa San Juan City, o kaya mag-video call kami para ipakita ang unit.'),
    ],
    vid='7LmQcC9b1_M', vtitle='Ford EcoSport ABS Repair & PMS Full Checkup',
))

# 3. used-cars-below-500k.html
pages.append(dict(
    filename='used-cars-below-500k.html', subdir='',
    title='Used Cars Below 500k Philippines | Used SUV Below 500k | GTACarsPH',
    desc='Used cars for sale below 500k in the Philippines. Second hand SUV below 500k, used SUVs and sedans within budget. GTACarsPH San Juan, Manila.',
    h1='Used Cars Below <span class="gold-text">\u20b1500k</span>',
    kicker='Mid-Range Cars',
    h2='Mga Maayos na Second Hand Cars at SUV \u2014 Below \u20b1500k',
    body=open('bin/content_used_cars_below500k.html', encoding='utf-8').read(),
    faqs=[
        ('Ano ang pinakamagandang used SUV below 500k?', 'Depende sa pangangailangan mo. For city driving, maganda ang EcoSport. For bigger family needs, Everest. Tutulong kami sa pag-suggest.'),
        ('May downpayment plans ba?', 'May financing options na maaaring i-arrange. Sabihin mo ang sitwasyon mo at tutulong kami.'),
        ('Trusted ba kayong dealer?', 'Oo \u2014 daan-daang satisfied na customer sa Metro Manila ang dumaan na sa amin. Tingnan ang aming reviews at Happy Customers page.'),
    ],
    vid='7LmQcC9b1_M', vtitle='Ford EcoSport ABS Repair & PMS Full Checkup',
))

# 4. guides/hpg-clearance.html
pages.append(dict(
    filename='hpg-clearance.html', subdir='guides',
    title='HPG Clearance for Transfer of Ownership | Requirements PH | GTACarsPH',
    desc='HPG clearance requirements for transfer of ownership in the Philippines. Complete guide to HPG clearance, LTO check, and second hand car buying.',
    h1='HPG <span class="gold-text">Clearance</span> \u2014 Ilang Araw at Anong Kailangan',
    kicker='Buying a Used Car in PH',
    h2='HPG Clearance for Transfer of Ownership: Ang Kumpletong Gabay',
    body=open('bin/content_hpg_clearance.html', encoding='utf-8').read(),
    faqs=[
        ('Ilang araw bago lumabas ang HPG clearance?', 'Karaniwang 3\u20135 araw ng trabaho, minsan mas mabilis. Mas okay unahin ito kung may deadline ka sa LTO.'),
        ('Saan kukuha ng HPG clearance sa Metro Manila?', 'Main office ng HPG sa Camp Crame o sa mga satellite offices. Tutulong kami sa iyo na malaman ang pinakamalapit.'),
        ('Magkano ang HPG clearance?', 'May pormal na processing fee na maliit; tandaan lang na may mga extra charges minsan kung through fixer \u2014 iwasan yang shortcut.'),
        ('Kailangan ba ang HPG clearance para sa lahat?', 'Sa pagtransfer ng ownership sa LTO, oo \u2014 ito ang karaniwang requirement para sa second hand units.'),
    ],
    vid='ekJFT3Inhw0', vtitle='HPG Clearance & LTO Check Bago Bumili ng Second Hand Car',
))

# 5. guides/encumbered-car.html
pages.append(dict(
    filename='encumbered-car.html', subdir='guides',
    title='Encumbered na Sasakyan? | Certificate of Registration | GTACarsPH',
    desc='Ano ang encumbered na sasakyan? Encumbered certificate of registration explained. Ano ang dapat gawin bago bumili ng used car sa Pilipinas.',
    h1='Encumbered na <span class="gold-text">Sasakyan</span> \u2014 Ano ang Dapat Gawin',
    kicker='Ownership & Documentation',
    h2='Encumbered Certificate of Registration: Gabay para sa Buyer',
    body=open('bin/content_encumbered_car.html', encoding='utf-8').read(),
    faqs=[
        ('Paano malalaman kung encumbered ang sasakyan?', 'Tingnan ang CR (Certificate of Registration) kung may naka-print na "encumbered" o listahan ng financing company. Maaari ring i-verify sa LTO.'),
        ('Pwede bang ma-transfer ang encumbered car?', 'Hindi habang naka-encumber pa. Kailangan munang ma-settle at ma-cancel ang lien bago mag-transfer.'),
        ('Sino ang may karapatan hangga\'t encumbered?', 'Ang financing company ang may kinikilala pa rin na may claim hanggang ma-settle. Ang may-ari lang ang makakapag-clear nito.'),
        ('Bumili ba ng encumbered car?', 'Pwede kung may malinaw na usapan na sila ang magcclear, at nasa kontrata. Pero mas safe na bumili ng fully settled unit.'),
    ],
    vid='taWXMwPn7nc', vtitle='Encumbered na Sasakyan? Ano ang Dapat Gawin Bago Bumili ng Used Car PH',
))

# 6. ford-transmission-malfunction.html
pages.append(dict(
    filename='ford-transmission-malfunction.html', subdir='',
    title='Ford Transmission Malfunction Service Now | DPS6 Fix Philippines | GTACarsPH',
    desc='Ford transmission malfunction service now message? Learn the common causes, DPS6 troubles, and how GTACarsPH fixes Ford transmission problems in the Philippines.',
    h1='Ford "Transmission Malfunction" \u2014 <span class="gold-text">Service Now</span>',
    kicker='Ford Repair',
    h2='Ano ang Ibig Sabihin ng Transmission Malfunction Warning?',
    body=open('bin/content_transmission.html', encoding='utf-8').read(),
    faqs=[
        ('Ano ang DPS6?', 'Ang 6-speed PowerShift transmission ng Ford na dual-clutch, gamit sa Fiesta, Focus, at 1.5L EcoSport sa Pilipinas.'),
        ('Magkano ang repair ng transmission malfunction?', 'Depende sa diagnosis. Minsan software/actuator lang; minsan kailangan clutch pack o TCM. Pa-scan muna namin para sigurado.'),
        ('Safe bang bumili ng Ford na may DPS6?', 'Oo kung maayos ang condition at na-scan. Basta alam mo na may pedigreed na shop na nakaka-repair nito \u2014 tulad namin.'),
        ('Pwede bang i-drive kung may transmission warning?', 'Sa limit mode, puwede mong i-drive ng dahan-dahan papunta sa shop, pero huwag mong pilitin. I-park mo na at tumawag sa amin.'),
    ],
    vid='B-Dwt80qEuk', vtitle='Ford Transmission Malfunction Service Now DPS6 Fix',
))

# 7. car-aircon-repair.html
pages.append(dict(
    filename='car-aircon-repair.html', subdir='',
    title='Mahina ang Aircon ng Kotse? | ECV Compressor Fix | GTACarsPH',
    desc='Mahina ang aircon ng kotse? ECV compressor repair, magkano pagawa ng aircon. Ford aircon fix sa GTACarsPH San Juan, Metro Manila.',
    h1='Aircon ng Kotse \u2014 <span class="gold-text">Mahina ang Lamig</span>?',
    kicker='Aircon Repair',
    h2='Bakit Mahina ang Aircon ng Kotse at Ano ang ECV?',
    body=open('bin/content_aircon.html', encoding='utf-8').read(),
    faqs=[
        ('Magkano ang pagawa ng aircon ng kotse?', 'Depende sa problema. Minsan magaan lang ang ECV o refill; minsan mas malaki. Kailangan i-inspect muna.'),
        ('Ano ang pinakakaraniwang aircon problem sa Ford?', 'Problema sa ECV o compressor clutch, at minsan sa refrigerant leak. Lahat natutukoy sa aming check.'),
        ('Gaano katagal mag-repair ng AC?', 'Ilang oras hanggang isang araw depende kung kailangan ng parts. Sinasabi namin sa iyo ang estimate bago magsimula.'),
    ],
    vid='wVcRHtQCdhI', vtitle='Aircon ng Kotse Mahina Lamig? ECV Compressor Fix',
))

# 8. ford-ranger-everest-repair.html
pages.append(dict(
    filename='ford-ranger-everest-repair.html', subdir='',
    title='Ford Ranger & Everest Repair Philippines | Problems & Change Oil | GTACarsPH',
    desc='Ford Ranger and Everest repair, common problems, change oil service in the Philippines. GTACarsPH independent Ford service in San Juan, Metro Manila.',
    h1='Ford Ranger &amp; <span class="gold-text">Everest</span> Repair',
    kicker='Ford Service',
    h2='Ranger at Everest: Mga Karaniwang Problema at Tamang PMS',
    body=open('bin/content_ranger_everest.html', encoding='utf-8').read(),
    faqs=[
        ('Magkano ang change oil ng Ford Ranger?', 'Depende sa oil type at filter. Nag-a-assist kami sa tamang recommendation base sa unit mo.'),
        ('Ano ang karaniwang sira ng Everest?', 'Minsan sa turbo, aircon, brakes, at electronics. Regular PMS ang best defense.'),
        ('Kaya ba ninyo ang 4WD ng Ranger?', 'Oo, kaya namin i-check at i-maintain ang transfer case at 4WD system.'),
        ('May warranty ba ang repair?', 'Bawat repair ay may kanya-kanyang warranty sa parts at labor \u2014 tanungin kami para sa detalye.'),
    ],
    vid='7LmQcC9b1_M', vtitle='Ford EcoSport ABS Repair & PMS Full Checkup',
))

# ------------------------------------------------------------------
os.makedirs('guides', exist_ok=True)
for p in pages:
    out = build(**p)
    path = os.path.join(p['subdir'], p['filename']) if p.get('subdir') else p['filename']
    with open(path, 'w', encoding='utf-8') as f:
        f.write(out)
    print('WROTE', path)
print('DONE \u2014 8 pages generated')