"""Build the static BOSPHO site from snapshots of the old site + new textile content.

usage: python3 build.py <snap_dir> <site_dir>
site_dir must already contain assets/, catalogues/, favicon.svg
"""
import os, re, sys, html

SNAP, SITE = sys.argv[1], sys.argv[2]
LANGS = ['en', 'fr', 'ar']
PAGES = {  # snapshot stem -> url path (no leading slash, '' = home)
    'index': 'cosmetics/',
    'brands_bosphoderm': 'brands/bosphoderm/',
    'brands_bosphoclean': 'brands/bosphoclean/',
    'brands_bosphotex': 'brands/bosphotex/',
}
ARROW = ('<svg class="arrow-icon" aria-hidden="true" viewBox="0 0 18 18" fill="none" '
         'xmlns="http://www.w3.org/2000/svg"><path d="M5 13 13 5"></path><path d="M7 5h6v6"></path></svg>')

TITLES = {
    '': {l: 'BOSPHO Chemical & Textile Industries' for l in LANGS},
    'cosmetics/': {'en': 'Cosmetics & Home Care – Bosphoderm, Bosphoclean, Bosphotex | BOSPHO',
                   'fr': 'Cosmétique & Entretien – Bosphoderm, Bosphoclean, Bosphotex | BOSPHO',
                   'ar': 'مستحضرات التجميل والعناية المنزلية | BOSPHO'},
    'brands/bosphoderm/': {l: 'BOSPHODERM – Dermocosmetics | BOSPHO' for l in LANGS},
    'brands/bosphoclean/': {l: 'BOSPHOCLEAN – Home & Professional Cleaning | BOSPHO' for l in LANGS},
    'brands/bosphotex/': {l: 'BOSPHOTEX – Cleaning Textiles | BOSPHO' for l in LANGS},
}
DESC = 'BOSPHO Chemical & Textile Industries: textile & apparel production management in Istanbul, and three Turkish specialist brands — Bosphoderm, Bosphoclean, Bosphotex — for B2B distribution.'

CHOOSER = {
    'en': dict(kicker='WHAT ARE YOU LOOKING FOR?', t_label='PRODUCTION MANAGEMENT · ISTANBUL', t_h='Textile &amp; Apparel',
               t_p='Apparel production management in Istanbul, from sampling to shipment.', t_b='Explore textile',
               c_label='BOSPHODERM · BOSPHOCLEAN · BOSPHOTEX', c_h='Cosmetics &amp; Home Care',
               c_p='Dermocosmetics, cleaning chemistry and cleaning textiles from our three specialist brands.', c_b='Explore brands',
               nav='Textile'),
    'fr': dict(kicker='QUE RECHERCHEZ-VOUS ?', t_label='GESTION DE PRODUCTION · ISTANBUL', t_h='Textile &amp; Habillement',
               t_p='Gestion de production textile à Istanbul, de l’échantillon à l’expédition.', t_b='Découvrir le textile',
               c_label='BOSPHODERM · BOSPHOCLEAN · BOSPHOTEX', c_h='Cosmétique &amp; Entretien',
               c_p='Dermocosmétique, chimie d’entretien et textiles de nettoyage par nos trois marques spécialisées.', c_b='Voir les marques',
               nav='Textile'),
    'ar': dict(kicker='ما الذي تبحث عنه؟', t_label='إدارة الإنتاج · إسطنبول', t_h='المنسوجات والملابس',
               t_p='إدارة إنتاج الملابس في إسطنبول، من العينة حتى الشحن.', t_b='اكتشف قسم المنسوجات',
               c_label='BOSPHODERM · BOSPHOCLEAN · BOSPHOTEX', c_h='مستحضرات التجميل والعناية المنزلية',
               c_p='مستحضرات العناية بالبشرة وكيمياء التنظيف ومنسوجات التنظيف من علاماتنا الثلاث المتخصصة.', c_b='استكشف العلامات',
               nav='المنسوجات'),
}
HERO = {
    'en': ('Choose your<br><em>business line.</em>', 'BOSPHO works in two fields: textile &amp; apparel production, and cosmetics &amp; home care.'),
    'fr': ('Choisissez votre<br><em>secteur.</em>', 'BOSPHO intervient dans deux domaines : la production textile &amp; habillement, et la cosmétique &amp; l’entretien.'),
    'ar': ('اختر<br><em>مجال عملك.</em>', 'تعمل BOSPHO في مجالين: إنتاج المنسوجات والملابس، ومستحضرات التجميل والعناية المنزلية.'),
}


def head(title, lang, path, extra=''):
    return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(DESC)}">
<link rel="canonical" href="https://bosphoindustries.com/{path}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:type" content="website">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/index-DTtv1AVH.css"><link rel="stylesheet" href="/assets/additions.css">{extra}
</head><body>'''


FOOT = '<script src="/assets/site.js" defer></script></body></html>\n'


def prefix(lang):
    return '' if lang == 'en' else '/' + lang


def lang_links(lang, path):
    out = []
    for l in LANGS:
        cls = 'active' if l == lang else ''
        out.append(f'<a class="{cls}" href="{prefix(l)}/{path}" hreflang="{l}">{l.upper()}</a>')
    return '<div class="language" aria-label="Language selector">' + ''.join(out) + '</div>'


def transform(stem, lang):
    path = PAGES[stem]
    raw = open(os.path.join(SNAP, f'{stem}.{lang}.html'), encoding='utf-8').read()
    main = raw[raw.index('<main'):raw.index('</main>') + 7]
    main = main.replace('<!-- -->', '')
    p = prefix(lang)
    # internal links: the old home content now lives at /cosmetics/, the root is the chooser
    main = re.sub(r'href="/brands/([a-z]+)"', lambda m: f'href="{p}/brands/{m.group(1)}/"', main)
    main = main.replace('<a class="back-link" href="/"', f'<a class="back-link" href="{p}/cosmetics/#brands"')
    main = main.replace('href="/#', f'href="{p}/cosmetics/#').replace('href="/"', f'href="{p}/"')
    # language selector -> real links
    main = re.sub(r'<div class="language"[^>]*>.*?</div>', lang_links(lang, path), main, count=1, flags=re.S)
    c = CHOOSER[lang]
    if stem == 'index':
        main = main.replace('<div class="nav-links">', f'<div class="nav-links"><a href="/textile/">{c["nav"]}</a>', 1)
    else:
        main = main.replace('<a class="current-brand"', f'<a class="nav-textile" href="/textile/">{c["nav"]}</a><a class="current-brand"', 1)
    title = TITLES[path][lang]
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="https://bosphoindustries.com{prefix(l)}/{path}">' for l in LANGS)
    return head(title, lang, (lang + '/' if lang != 'en' else '') + path, alt) + main + FOOT


def gate(lang):
    """Root page: logo, language and the two cards only."""
    p = prefix(lang)
    c = CHOOSER[lang]
    h1, intro = HERO[lang]
    d = 'rtl' if lang == 'ar' else 'ltr'
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="https://bosphoindustries.com{prefix(l)}/">' for l in LANGS)
    return head(TITLES[''][lang], lang, (lang + '/' if lang != 'en' else ''), alt) + f'''<main dir="{d}" class="gate"><header class="site-header"><nav class="nav shell"><a class="group-logo" href="{p}/" aria-label="Bospho home"><span class="logo-mark">B</span><span><b>BOSPHO</b><small>CHEMICAL &amp; TEXTILE INDUSTRIES</small></span></a>{lang_links(lang, '')}</nav></header>
<section class="choose choose-hero shell" id="top"><div class="choose-head"><p class="eyebrow"><span></span>{c["kicker"]}</p><h1>{h1}</h1><p>{intro}</p></div><div class="choose-grid">
<a class="choose-card choose-textile" href="/textile/"><p>{c["t_label"]}</p><h3>{c["t_h"]}</h3><span>{c["t_p"]}</span><b>{c["t_b"]}{ARROW}</b></a>
<a class="choose-card choose-cosmetics" href="{p}/cosmetics/"><div class="choose-thumbs"><img src="/assets/bosphoderm-pdrn.webp" alt=""><img src="/assets/bosphoclean-family.webp" alt=""><img src="/assets/bosphotex-2026-hero.webp" alt=""></div><p>{c["c_label"]}</p><h3>{c["c_h"]}</h3><span>{c["c_p"]}</span><b>{c["c_b"]}{ARROW}</b></a>
</div></section><footer class="gate-foot shell"><a href="mailto:info@bosphoindustries.com">info@bosphoindustries.com</a><span>© 2026 BOSPHO GROUP</span></footer></main>''' + FOOT


def write(rel, content):
    full = os.path.join(SITE, rel, 'index.html')
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)
    print('wrote', os.path.relpath(full, SITE), len(content))


for stem, path in PAGES.items():
    for lang in LANGS:
        write((lang + '/' if lang != 'en' else '') + path, transform(stem, lang))
for lang in LANGS:
    write(lang + '/' if lang != 'en' else '', gate(lang))

# ---- textile page (EN) -------------------------------------------------
home_en = open(os.path.join(SNAP, 'index.en.html'), encoding='utf-8').read()
strip = home_en[home_en.index('<div class="contact-strip">'):home_en.index('<nav')]
footer = home_en[home_en.index('<footer'):home_en.index('</footer>') + 9].replace('<!-- -->', '')

services = [
    ('Factory matching', 'We place each style with the manufacturer best suited to its fabric, construction and volume.'),
    ('Sampling &amp; development', 'Proto, fit and salesman samples, developed and revised with you until approved.'),
    ('Production follow-up', 'Daily follow-up on the line: fabric, trims, cutting, sewing and finishing, against your deadline.'),
    ('Quality control', 'Inline and final inspections before goods leave Istanbul.'),
    ('Logistics &amp; documentation', 'Packing, export documents and shipment coordination to your warehouse.'),
]
steps = [
    ('Brief', 'Send your tech pack, references or a sample. We come back with a price and timeline.'),
    ('Sample', 'We develop the sample and refine it until you approve fit and quality.'),
    ('Bulk production', 'Production runs with our partner manufacturer while we follow every stage.'),
    ('QC &amp; shipment', 'Final inspection, packing and dispatch, with documents ready for customs.'),
]
why = [
    ('Speed', 'Short lead times and quick reorders for fast-moving collections.'),
    ('Proximity', 'A few days by road to most of Europe.'),
    ('Ecosystem', 'Fabric, trims, printing and finishing suppliers in the same city.'),
    ('Flexibility', 'Order sizes and delivery plans discussed per project.'),
]
svc_html = ''.join(f'<article><span>{i:02d}</span><h3>{t}</h3><small>{d}</small></article>' for i, (t, d) in enumerate(services, 1))
step_html = ''.join(f'<li><span>{i:02d}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(steps, 1))
why_html = ''.join(f'<div><h3>{t}</h3><p>{d}</p></div>' for t, d in why)

textile = head('Textile & Apparel Production Management in Istanbul | BOSPHO', 'en', 'textile/') + f'''<main dir="ltr" class="theme-textile"><header class="site-header">{strip}<nav class="nav shell"><a class="group-logo" href="/" aria-label="Bospho home"><span class="logo-mark">B</span><span><b>BOSPHO</b><small>CHEMICAL &amp; TEXTILE INDUSTRIES</small></span></a><a class="current-brand" href="/textile/">TEXTILE &amp; APPAREL</a><a class="nav-cta" href="#contact">Start a project{ARROW}</a></nav><div class="mobile-contact-dock"><a href="mailto:info@bosphoindustries.com"><span>EMAIL</span><b>info@bosphoindustries.com</b></a><a href="#contact">Start a project{ARROW}</a></div></header>
<section class="brand-hero shell"><div class="brand-hero-copy"><a class="back-link" href="/">{ARROW}BOSPHO home</a><p class="eyebrow"><span></span>ISTANBUL · APPAREL PRODUCTION MANAGEMENT</p><h1 class="textile-h1">Your production partner in Istanbul.</h1><p>From sampling to shipment, we manage your apparel production through a vetted network of specialised manufacturers in Türkiye. One point of contact, full accountability.</p><div class="hero-actions"><a class="button primary" href="#contact">Send your tech pack{ARROW}</a><a class="button text" href="#process">How we work{ARROW}</a></div></div>
<div class="textile-visual" aria-hidden="true"><i class="coordinate">41.0082° N<br>28.9784° E</i><ol><li><span>01</span>Brief</li><li><span>02</span>Sample</li><li><span>03</span>Bulk production</li><li><span>04</span>QC &amp; shipment</li></ol><p>SAMPLE TO SHIPMENT · ONE TEAM</p></div></section>
<div class="brand-facts"><div class="shell"><div><strong>Istanbul</strong><span>PRODUCTION BASE</span></div><div><strong>1</strong><span>POINT OF CONTACT</span></div><div><strong>QC</strong><span>BEFORE EVERY SHIPMENT</span></div><p>Production managed in Türkiye for international brands.</p></div></div>
<section class="section shell" id="services"><div class="section-head"><div><p class="kicker">01 — WHAT WE DO</p><h2>Production under one roof of responsibility.</h2></div><p>You work with one team. We handle the manufacturers, the follow-up and the details.</p></div><div class="service-grid">{svc_html}</div></section>
<section class="steps-band" id="process"><div class="shell"><p class="kicker light">02 — HOW IT WORKS</p><h2>Four steps from brief to delivery.</h2><ol class="steps">{step_html}</ol></div></section>
<section class="section shell" id="why"><div class="section-head"><div><p class="kicker">03 — WHY ISTANBUL</p><h2>Close to your market.<br>Fast on the floor.</h2></div><p>Istanbul combines garment know-how, supplier density and short routes to Europe.</p></div><div class="why-grid">{why_html}</div></section>
<section class="wholesale" id="contact"><div class="shell wholesale-grid"><div><p class="kicker light">04 — START A PROJECT</p><h2>Tell us what you want to produce.</h2><p>Send your tech pack or a short brief. We will reply with next steps, an indicative price and a timeline.</p><div class="contact-direct"><span>DIRECT EMAIL</span><a href="mailto:info@bosphoindustries.com?subject=Production%20enquiry">info@bosphoindustries.com{ARROW}</a><small>Attach your tech pack, sketches or reference photos to the email.</small></div></div>
<form data-kind="textile"><div class="form-grid"><label><span>Full name</span><input required type="text" autocomplete="name" name="name"></label><label><span>Company</span><input required type="text" autocomplete="organization" name="company"></label><label><span>Business email</span><input required type="email" autocomplete="email" name="email"></label><label><span>Country</span><input required type="text" autocomplete="country-name" name="market"></label><label><span>Product type</span><input type="text" name="product" placeholder="e.g. jersey dresses, woven shirts"></label><label><span>Estimated quantity per style</span><input type="text" name="quantity"></label><label><span>Target delivery date</span><input type="text" name="delivery" placeholder="e.g. March 2027"></label></div><label><span>Message</span><textarea name="message" aria-label="Message" rows="3"></textarea></label><button type="submit">Send request{ARROW}</button></form></div></section>
{footer}</main>''' + FOOT
write('textile/', textile)

# 404 -> home
open(os.path.join(SITE, '404.html'), 'w').write(head('Page not found | BOSPHO', 'en', '') +
    '<main dir="ltr" class="shell" style="padding:120px 0;text-align:center"><p class="kicker">404</p><h2 style="font:400 48px Georgia,serif">Page not found.</h2><p style="margin:24px 0"><a class="button primary" href="/">Back to BOSPHO home</a></p></main>' + FOOT)
open(os.path.join(SITE, 'CNAME'), 'w').write('bosphoindustries.com\n')
open(os.path.join(SITE, '.nojekyll'), 'w').write('')
print('done')
