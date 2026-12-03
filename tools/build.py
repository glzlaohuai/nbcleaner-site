#!/usr/bin/env python3
"""Generate the static NB Cleaner site in every supported language.

Usage: python3 tools/build.py

The landing page is built from the App Store listing (tools/listing/<lang>.json, copied from
the app repository by tools/sync.py), so the site and the store always say the same thing.
The privacy policy, the support page and the interface text live in tools/i18n/<lang>.json.
English is served at /, other languages at /<slug>/. No analytics, cookies or third-party
requests.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
I18N, LISTING = ROOT / 'tools' / 'i18n', ROOT / 'tools' / 'listing'
HOST = 'nbcleaner.hiimobapps.cn'
BASE = f'https://{HOST}/'
EMAIL = '494763134@qq.com'
UPDATED = '2026-12-03'   # date shown on the privacy policy and in the sitemap
# Set once the app is publicly available; until then the button says "coming soon".
APP_STORE_URL = None
# Language file -> URL folder. Same set as the app's localizations.
LANGS = {'en': '', 'zh-Hans': 'zh', 'zh-Hant': 'zh-hant', 'ja': 'ja', 'ko': 'ko', 'de': 'de', 'fr': 'fr', 'es': 'es', 'pt-BR': 'pt-br'}
PAGES = {'index': '', 'privacy': 'privacy.html', 'support': 'support.html'}
# Lines per block of the store description: intro, four feature sections, tools, two
# principles, Pro (title, lead-in, four bullets), subscription terms, Terms of Use link.
LISTING_SHAPE = [1, 6, 2, 2, 2, 7, 2, 2, 6, 1, 1]
SHOT_W, SHOT_H = 600, 1304
e = html.escape
CURRENT, LAZY = ' aria-current="true"', ' loading="lazy"'


def listing(code):
    """The store listing for one language, split into the sections the page lays out."""
    d = json.loads((LISTING / f'{code}.json').read_text())
    blocks = [b.split('\n') for b in d['description'].split('\n\n')]
    if [len(b) for b in blocks] != LISTING_SHAPE:
        raise SystemExit(f'{code}: the store description no longer has the sections this page expects: {[len(b) for b in blocks]}')

    def section(lines):
        return {'title': lines[0], 'text': [l for l in lines[1:] if not l.startswith('• ')],
                'bullets': [l[2:] for l in lines[1:] if l.startswith('• ')]}

    terms = re.fullmatch(r'(.*?)\s*[:：]\s*(https://\S+)', blocks[10][0])
    if not terms:
        raise SystemExit(f'{code}: the store description must end with the Terms of Use link')
    return {'name': d['name'], 'brand': re.split(r'\s*[:：]\s*', d['name'])[0], 'subtitle': d['subtitle'],
            'promo': d['promotionalText'], 'intro': blocks[0][0], 'features': [section(b) for b in blocks[1:5]],
            'tools': section(blocks[5]), 'principles': [section(b) for b in blocks[6:8]], 'pro': section(blocks[8]),
            'pro_terms': blocks[9][0], 'terms_label': terms.group(1), 'terms_url': terms.group(2)}


def load():
    out = {}
    for code, slug in LANGS.items():
        t = json.loads((I18N / f'{code}.json').read_text())
        t['code'], t['slug'], t['store'] = code, slug, listing(code)
        t['prefix'] = '../' if slug else ''          # path from a page to the site root
        t['shots_dir'] = slug or 'en'
        out[code] = t
    return out


def url(t, page):
    return BASE + (t['slug'] + '/' if t['slug'] else '') + PAGES[page]


def head(t, all_t, page, title, desc):
    brand = t['store']['brand']
    alternates = ''.join(f'<link rel="alternate" hreflang="{o["meta"]["lang"]}" href="{url(o, page)}">\n' for o in all_t.values())
    langs = ''.join(
        f'<li><a href="{t["prefix"]}{o["slug"] + "/" if o["slug"] else ""}{PAGES[page]}" hreflang="{o["meta"]["lang"]}" lang="{o["meta"]["lang"]}"'
        f'{CURRENT if o is t else ""}>{e(o["meta"]["label"])}</a></li>' for o in all_t.values())
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebSite', '@id': BASE + '#website', 'name': 'NB Cleaner', 'url': BASE, 'inLanguage': [o['meta']['lang'] for o in all_t.values()]},
        {'@type': 'WebPage', '@id': url(t, page) + '#webpage', 'url': url(t, page), 'name': title, 'description': desc, 'inLanguage': t['meta']['lang'], 'isPartOf': {'@id': BASE + '#website'}}]}
    if page == 'index':
        ld['@graph'].append({'@type': 'MobileApplication', 'name': t['store']['name'], 'operatingSystem': 'iOS 18.0', 'applicationCategory': 'UtilitiesApplication',
                             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'publisher': {'@type': 'Organization', 'name': 'hiimobapps'}})
    p = t['prefix']
    return f'''<!doctype html>
<html lang="{t['meta']['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url(t, page)}">
{alternates}<link rel="alternate" hreflang="x-default" href="{url(all_t['en'], page)}">
<link rel="icon" href="{p}assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{p}assets/icon.png">
<meta name="theme-color" content="#F5F4F0" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0C1013" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(brand)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(t, page)}">
<meta property="og:locale" content="{t['meta']['locale']}">
<meta property="og:image" content="{BASE}assets/icon.png">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="{p}assets/styles.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="bar"><div class="wrap bar-in">
<a class="brand" href="./"><img src="{p}assets/icon.png" alt="" width="32" height="32"><span>{e(brand)}</span></a>
<nav><a href="./#features">{e(t['nav'][0])}</a><a href="support.html">{e(t['nav'][1])}</a><a href="privacy.html">{e(t['nav'][2])}</a>
<details class="langs"><summary aria-label="{e(t['language_label'])}">{e(t['meta']['label'])}</summary><ul>{langs}</ul></details></nav>
</div></header>
'''


def foot(t):
    return f'''<footer class="foot"><div class="wrap foot-in">
<span>{e(t['foot_rights'])}</span>
<span><a href="privacy.html">{e(t['nav'][2])}</a> · <a href="support.html">{e(t['nav'][1])}</a> · {e(t['foot_contact'])}: <a href="mailto:{EMAIL}">{EMAIL}</a></span>
</div></footer>
</body>
</html>
'''


def cta(t):
    if APP_STORE_URL:
        return f'<a class="btn primary" href="{APP_STORE_URL}">{e(t["cta"])}</a>'
    return f'<span class="btn primary soon" aria-disabled="true">{e(t["cta_soon"])}</span>'


def shot(t, name, lazy=True):
    return (f'<div class="phone"><img src="{t["prefix"]}assets/shots/{t["shots_dir"]}/{name}.webp" alt="{e(t["shots"][name])}" '
            f'width="{SHOT_W}" height="{SHOT_H}"{LAZY if lazy else ""}></div>')


def card(s, tag='article'):
    text = ''.join(f'<p>{e(x)}</p>' for x in s['text'])
    bullets = '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in s['bullets']) + '</ul>' if s['bullets'] else ''
    return f'<{tag}><h2>{e(s["title"])}</h2>{text}{bullets}</{tag}>'


def index(t, all_t):
    s = t['store']
    return head(t, all_t, 'index', s['name'], s['promo']) + f'''<main>
<section class="hero"><div class="wrap hero-in">
<div class="hero-copy">
<p class="kicker">{e(s['name'])}</p>
<h1>{e(s['subtitle'])}</h1>
<p class="lead">{e(s['promo'])}</p>
<div class="actions">{cta(t)}<a class="btn" href="support.html">{e(t['cta_support'])}</a></div>
<p class="fine">{e(t['requirements'])}</p>
</div>
<div class="hero-shot">{shot(t, 'home', lazy=False)}</div>
</div></section>
<section class="wrap intro"><p>{e(s['intro'])}</p></section>
<section id="features" class="wrap grid">{''.join(card(x) for x in s['features'])}</section>
<section class="wrap split" aria-label="{e(t['screenshots_label'])}">
<div class="split-shot">{shot(t, 'tools')}</div>
{card(s['tools'], 'div')}
</section>
<section class="wrap grid">{''.join(card(x) for x in s['principles'])}</section>
<section class="wrap pro">{card(s['pro'], 'div')}
<p class="fine">{e(s['pro_terms'])}</p>
<p class="fine"><a href="{s['terms_url']}" rel="noopener">{e(s['terms_label'])}</a> · <a href="privacy.html">{e(t['privacy_title'])}</a></p>
<div class="actions">{cta(t)}</div>
</section>
</main>
''' + foot(t)


def doc(t, all_t, page, title, desc, body):
    return head(t, all_t, page, f'{title} | {t["store"]["brand"]}', desc) + f'<main class="wrap doc"><h1>{e(title)}</h1>{body}</main>\n' + foot(t)


def privacy(t, all_t):
    mail = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    body = f'<p class="sub">{e(t["updated_label"])} {UPDATED}</p>' + ''.join(
        f'<h2>{e(h)}</h2>' + ''.join(f'<p>{e(x).replace("{email}", mail)}</p>' for x in ps) for h, ps in t['privacy'])
    return doc(t, all_t, 'privacy', t['privacy_title'], t['privacy_desc'], body)


def support(t, all_t):
    s = t['support']
    faq = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])
    body = f'''<p class="lead">{e(s['intro'])}</p>
<p class="contact">{e(s['email_label'])}: <a href="mailto:{EMAIL}?subject=NB%20Cleaner">{EMAIL}</a></p>
<h2>{e(s['faq_title'])}</h2>{faq}
<h2>{e(s['reqs_title'])}</h2><p>{e(s['reqs'])}</p>'''
    return doc(t, all_t, 'support', t['support_title'], t['support_desc'], body)


def main():
    all_t = load()
    for t in all_t.values():
        out = ROOT / t['slug'] if t['slug'] else ROOT
        out.mkdir(exist_ok=True)
        (out / 'index.html').write_text(index(t, all_t))
        (out / 'privacy.html').write_text(privacy(t, all_t))
        (out / 'support.html').write_text(support(t, all_t))
    urls = ''
    for page in PAGES:
        links = ''.join(f'    <xhtml:link rel="alternate" hreflang="{o["meta"]["lang"]}" href="{url(o, page)}" />\n' for o in all_t.values())
        links += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{url(all_t["en"], page)}" />\n'
        for t in all_t.values():
            urls += f'  <url>\n    <loc>{url(t, page)}</loc>\n    <lastmod>{UPDATED}</lastmod>\n{links}  </url>\n'
    (ROOT / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}</urlset>\n')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /tools/\n\nSitemap: {BASE}sitemap.xml\n')
    (ROOT / 'CNAME').write_text(HOST)
    (ROOT / '.nojekyll').write_text('')
    print('built', len(list(ROOT.rglob('*.html'))), 'pages in', len(all_t), 'languages')


if __name__ == '__main__':
    main()
