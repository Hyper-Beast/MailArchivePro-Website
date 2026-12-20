"""Build the static Cloudflare Pages upload with Python 3.10+ and no packages."""
from datetime import date
from html import escape, unescape
from pathlib import Path
import json
import zipfile

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'dist'
ARCHIVE = ROOT / 'build' / 'mailarchivepro-site.zip'
REPO = 'https://github.com/Hyper-Beast/MailArchivePro-Website'
HOST = 'https://mailarchivepro.kirin.work'
STORE = 'https://apps.microsoft.com/detail/9nf5ljnfhjbg?cid=mailarchivepro_website'
PRICE = 'US$9.99'
HOLIDAY_PRICE = 'US$4.99'
HOLIDAY_START = '2026-12-07T00:00:00Z'
HOLIDAY_END = '2027-01-07T00:00:00Z'  # Exclusive, matching the Store's UTC schedule.
VERIFICATION = 'googlef1d60b955693db8b.html'


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


strings = {p.stem: load(p) for p in sorted((ROOT / 'locales').glob('*.json'))}
store = load('store.json')
media = load('media.json')
assert len(strings) == 10 and strings.keys() == store.keys()
releases = load('changelog.json')
assert releases and len({r['version'] for r in releases}) == len(releases)
for release in releases:
    parts = release['version'].split('.')
    assert len(parts) == 4 and all(p.isdecimal() for p in parts)
    date.fromisoformat(release['date'])
    assert release['notes'].keys() == strings.keys(), release['version']
    for entry in release['notes'].values():
        assert entry['title'].strip() and entry['changes'] and all(line.strip() for line in entry['changes'])
releases.sort(key=lambda r: (r['date'], tuple(map(int, r['version'].split('.')))), reverse=True)
# Slug, first screenshot, icon, and questions answered on the guide.
guides = {
    'attachments': ('attachment-center', 2, 'link', ('qattachments',)),
    'repair': ('free-pst-repair', 9, 'shield', ('qrepair', 'qrecover')),
    'convert': ('ost-to-pst', 8, 'swap', ('qconvert',)),
    'ost': ('ost-viewer', 10, 'search', ('qost',)),
    'pst': ('pst-viewer', 5, 'mail', ('qoutlook',)),
    'messages': ('msg-eml-viewer', 1, 'file', ('qmessages', 'qoffline')),
    'exporting': ('email-export', 6, 'export', ('qpdf', 'qexport')),
}
routes = {'home': '', **{k: v[0] for k, v in guides.items()},
          'pricing': 'pricing', 'faq': 'faq', 'changes': 'changelog', 'privacy': 'privacy'}
icons = {
    'right': 'M9 5l7 7-7 7', 'left': 'M15 5l-7 7 7 7',
    'down': 'M6 9l6 6 6-6', 'arrow': 'M5 12h14m-6-6 6 6-6 6',
    'external': 'M6 18 18 6M7 6h11v11', 'close': 'M6 6l12 12M6 18 18 6',
    'menu': 'M3 7h18M3 17h18', 'globe': 'M2 12h20M12 2a10 10 0 1 0 .01 0M12 2a4.5 10 0 1 0 .01 0',
    'shield': 'M12 2 3.5 5.5V11Q4 18 12 22Q20 18 20.5 11V5.5ZM8.5 12l2.5 2.5 5-5',
    'swap': 'M3 7h17l-4-4m5 14H4l4 4', 'search': 'M10.5 3a7.5 7.5 0 1 0 .01 0M16 16l5 5',
    'mail': 'M4 4h16q2 0 2 2v12q0 2-2 2H4q-2 0-2-2V6q0-2 2-2ZM2 6l10 7L22 6',
    'file': 'M5 2h9l5 5v15H5ZM14 2v6h5M9 12h6M9 16h5',
    'export': 'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
    'link': 'M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7L12 5M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7L12 19',
    'gallery': 'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM3 17l5-5 4 4 3-3 6 6M15.5 7a1.5 1.5 0 1 0 .01 0',
    'expand': 'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
    'windows': 'M2 2h9v9H2zM13 2h9v9h-9zM2 13h9v9H2zM13 13h9v9h-9z',
}


def icon(key):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" class="i-{key}"><path d="{icons[key]}"/></svg>'


def url(lang, page='home'):
    prefix = '' if lang == 'en-US' else lang.lower() + '/'
    return '/' + prefix + (routes[page] + '/' if routes[page] else '')


def render(lang, page):
    t = {k: escape(v) for k, v in strings[lang].items()}
    s = list(map(escape, store[lang]))
    captions = list(map(escape, media[lang]['captions']))
    home = url(lang)
    path = url(lang, page)
    localized = {l: url(l, page) for l in strings}
    alternate = ''.join(f'<link rel="alternate" hreflang="{l}" href="{HOST}{u}">\n'
                        for l, u in {**localized, 'x-default': localized['en-US']}.items())
    languages = ''.join(f'<a lang="{l}" hreflang="{l}" href="{u}"'
                        + (' aria-current="page"' if l == lang else '') + f'>{escape(strings[l]["name"])}</a>'
                        for l, u in localized.items())
    brand = f'<a class="brand" href="{home}"><img src="/assets/icon.png" width="38" height="38" alt="">MailArchive Pro</a>'
    store_link = f'href="{STORE}" target="_blank" rel="noopener noreferrer"'
    cta = f'<a class="btn primary" {store_link}>{icon("windows")}{t["get"]}</a>'
    github_icon = '<svg aria-hidden="true" class="github" viewBox="0 0 24 24"><path d="M12 .5a12 12 0 0 0-3.79 23.39c.6.11.82-.26.82-.58v-2.24c-3.34.73-4.04-1.42-4.04-1.42-.55-1.39-1.34-1.76-1.34-1.76-1.09-.75.08-.73.08-.73 1.21.09 1.84 1.24 1.84 1.24 1.07 1.84 2.81 1.31 3.5 1 .11-.78.42-1.31.76-1.61-2.67-.3-5.47-1.34-5.47-5.94 0-1.31.47-2.38 1.24-3.22-.12-.3-.54-1.52.12-3.18 0 0 1.01-.32 3.3 1.23a11.5 11.5 0 0 1 6 0c2.29-1.55 3.3-1.23 3.3-1.23.66 1.66.24 2.88.12 3.18.77.84 1.24 1.91 1.24 3.22 0 4.61-2.81 5.63-5.49 5.93.43.37.82 1.11.82 2.24v3.3c0 .32.22.7.83.58A12 12 0 0 0 12 .5Z"/></svg>'
    nav = f'''<a href="{home}#features">{t["features"]}</a>
      <a href="{home}#screenshots">{t["shots"]}</a>
      <a href="{url(lang, "pricing")}">{t["pricing"]}</a>
      <a href="{url(lang, "faq")}">{t["faq"]}</a>
      <a href="{url(lang, "changes")}">{t["changes"]}</a>
      <a class="repo" href="{REPO}" target="_blank" rel="noopener noreferrer">{github_icon}GitHub</a>'''
    header = f'''<header><div class="wrap bar">{brand}
      <nav id="nav">{nav}</nav>
      <div class="actions"><details class="languages"><summary aria-label="{t["name"]}">{icon("globe")}<span>{t["name"]}</span>{icon("down")}</summary>
      <div>{languages}</div></details>
      <a class="btn small" {store_link}>{t["download"]}{icon("external")}</a>
      <button class="hamburger" aria-label="{t["features"]} / {t["pricing"]} / {t["faq"]} / {t["changes"]} / GitHub" aria-controls="nav" aria-expanded="false">{icon("menu")}</button></div>
      </div></header>'''
    footer_links = f'''<a href="{home}">{t["home"]}</a><a href="{url(lang,"pricing")}">{t["pricing"]}</a>
      <a href="{url(lang,"faq")}">{t["faq"]}</a>
      <a href="{url(lang,"changes")}">{t["changes"]}</a>
      <a href="{url(lang,"privacy")}">{t["privacy"]}</a>'''
    footer = f'''<footer><div class="wrap">
      <div class="identity">{brand}<small>© 2026 Kirin Huang</small></div>
      <div class="footer-links">{footer_links}</div>
      <details class="support"><summary>
        {github_icon}GitHub {icon("down")}</summary>
      <div class="support-panel">
      <div class="compact-links">{footer_links}</div>
      <a href="{REPO}">GitHub {icon('external')}</a>
      <a href="{REPO}/issues/new?template=bug.yml">{t["bug"]}</a>
      <a href="{REPO}/issues/new?template=feature.yml">{t["feature"]}</a>
      <a href="{REPO}/discussions">{t["discuss"]}</a>
      <a href="{REPO}/releases">GitHub Releases {icon('external')}</a>
      <p>{t["warning"]}</p></div></details></div></footer>'''
    first = guides[page][1] if page in guides else 2
    order = [first] + [i for i in [3, 4, 5, 6, 7, 8, 9, 10, 1, 2] if i != first]
    image = f'/assets/{lang}-{first}.webp'
    dots = ''.join(f'<button data-image="/assets/{lang}-{n}.webp" aria-label="{captions[n-1]}" aria-pressed="{str(n == first).lower()}"></button>' for n in order)
    arrows = ''.join(f'<button class="round {k}" aria-label="{t[k]}">{icon(direction)}</button>'
                     for k, direction in [('previous', 'left'), ('next', 'right')])
    gallery = f'''<figure id="screenshots" aria-label="{t["shots"]}">
       <div class="stage">{arrows}<button class="frame" aria-label="{t["zoom"]}">
       <img class="shot" src="{image}" width="1600" height="900" fetchpriority="high" alt="{captions[first-1]}"><span>{icon('expand')}</span></button></div>
       <div class="dots">{dots}</div><figcaption aria-live="polite">{captions[first-1]}</figcaption>
       <dialog aria-label="{t["shots"]}"><button class="round close" aria-label="{t["close"]}">{icon("close")}</button>
       <div class="viewport"><img alt=""></div>{arrows}<span class="counter"></span></dialog></figure>'''

    def heading(text):
        return f'<h2>{text}</h2>' if page == 'home' else f'<h1>{text}</h1>'

    formats = 'MSG / EML / PDF'
    pricing_rows = [
        ('convert', t['freeUnlimited'], t['sameAsFree']),
        ('repair', t['freeUnlimited'], t['sameAsFree']),
        ('fileReading', t['freeUnlimited'], t['sameAsFree']),
        ('visibleExport', formats, formats),
        ('archiveReading', t['limit'], t['all']),
        ('attachmentScan', t['allAttachments'], t['sameAsFree']),
        ('attachmentSave', t['attachmentLimit'], t['allAttachments']),
    ]
    rows = ''.join(f'<tr data-feature="{key}"><th scope="row">{t[key]}</th><td>{free}</td><td>{paid}</td></tr>'
                   for key, free, paid in pricing_rows)
    joiner = '' if lang.startswith(('zh-', 'ja-')) else ' '
    free_features = joiner.join(t[k] for k in ('freeTools', 'freeFiles', 'freeExport'))
    reader_terms = joiner.join((t['readerLimit'], t['purchase']))
    holiday = ''
    if page in ('home', 'pricing'):
        holiday = f'''<aside class="holiday wrap" hidden>
          <a {store_link} title="{t["get"]}">
            <img src="/assets/gift.svg" width="66" height="64" alt="">
            <span class="occasion"><b>{t["holiday"]}</b>
              <time datetime="{HOLIDAY_END}" data-label="{t["holidayEnd"]}"></time></span>
            <span class="offer"><span>{t["holidayPlan"]}</span><del>{PRICE}</del> <b>{HOLIDAY_PRICE}</b></span>
            {icon("external")}
          </a></aside>'''
    price = f'''<section class="narrow pricing">{heading(t["pricing"])}
      <p>{free_features}</p><div class="comparison"><table><thead><tr><th>{t["features"]}</th>
      <th>{t["free"]}<strong>$0</strong></th><th>{t["paid"]}<strong class="lifetime">{PRICE}</strong></th></tr></thead>
      <tbody>{rows}</tbody></table></div><p>{reader_terms}</p><p>{t["attachmentTerms"]}</p><p class="note" data-holiday="{t["holidayNote"]}">{t["note"]}</p>{cta}</section>'''
    faq = {
        'qcost': free_features + '\n\n' + reader_terms + '\n\n' + t['attachmentTerms'],
        'qsystem': t['system'],
        'qattachments': t['openAttachments'] + ' ' + t['attachmentTerms'],
        'qost': t['openOst'] + ' ' + t['specialOst'],
        'qconvert': s[0],
        'qrepair': t['specialRepair'],
        'qrecover': s[1],
        'qoutlook': s[4],
        'qmessages': joiner.join((t['freeFiles'], t['openMessage'])),
        'qpdf': t['savePdf'],
        'qexport': s[7] + ' ' + s[8],
        'qoffline': s[3],
    }
    answers = ''.join(f'<details><summary>{t[q]}{icon("down")}</summary><p>{a}</p></details>' for q, a in faq.items())
    questions = f'<section class="narrow faq">{heading(t["questions"])}{answers}</section>'
    cards = ''
    def guide_title(key):
        return t.get(key + 'Title', t[key])

    for k, (_, _, glyph, _) in guides.items():
        if page != k:
            cards += f'''<a href="{url(lang,k)}"><div>{icon(glyph)}{icon("arrow")}</div>
              <h3>{guide_title(k)}</h3><p>{t[k+"Summary"]}</p></a>'''
    tools = f'<section id="features" class="wrap tools"><h2>{t["tools"]}</h2><div class="cards">{cards}</div></section>'
    title = f'{t[page]} | MailArchive Pro'
    desc = t['lead']
    if page == 'home':
        title = f'MailArchive Pro – {t["pageTitle"]}'
        body = f'''<div class="hero wrap">
          <h1>{t["title"]}<em>{t["accent"]}</em></h1><p>{desc}</p>
          <div class="buttons">{cta}<a class="btn secondary" href="#screenshots" id="show">{icon("gallery")}{t["shots"]}</a></div>
          {gallery}</div>{tools}{price}{questions}'''
    elif page in guides:
        title = f'{guide_title(page)} | MailArchive Pro'
        desc = t[page + 'Summary']
        extra = {
            'qconvert': [t['specialConvert'], s[11]],
            'qost': [s[6]],
            'qoutlook': [t['specialPst'], s[9]],
            'qmessages': [s[5]],
            'qattachments': [s[13]],
        }
        sections = ''
        for q in guides[page][3]:
            paragraphs = [faq[q], *extra.get(q, [])]
            if q == 'qconvert':
                paragraphs = [p.replace('OST2PST', '<a href="https://github.com/Hyper-Beast/OST2PST">OST2PST</a>') for p in paragraphs]
            sections += f'<h2>{t[q]}</h2>' + ''.join(f'<p>{p}</p>' for p in paragraphs)
        if page in ('ost', 'pst', 'exporting'):
            sections += f'<p>{t["freeExport"]}{joiner}{reader_terms}</p>'
        body = f'''<article class="wrap"><h1>{guide_title(page)}</h1><p>{desc}</p>{cta}{gallery}
          <div class="narrow">{sections}
          <a href="{url(lang,"pricing")}">{t["pricing"]} →</a></div></article>{tools}'''
    elif page == 'pricing':
        body, desc = price, joiner.join((t['freeTools'], t['freeFiles'], t['readerLimit']))
    elif page == 'faq':
        body, desc = questions + tools, t['questions'] + ' · ' + desc
    elif page == 'changes':
        entries = []
        for release in releases:
            version, day = release['version'], release['date']
            notes = release['notes'][lang]
            changes = ''.join(f'<li>{escape(line)}</li>' for line in notes['changes'])
            entries.append(f'''<section class="release" id="v{version}">
              <div class="version"><a href="#v{version}">{version}{icon("link")}</a>
              <span>{t["buildDate"]} <time datetime="{day}">{day}</time></span></div>
              <div><h2>{escape(notes["title"])}</h2><ul>{changes}</ul></div></section>''')
        body = f'''<div class="changelog wrap"><div class="log-heading"><h1>{t["changes"]}</h1>{cta}</div>
          {''.join(entries)}</div>'''
        desc = ' · '.join(f'{r["version"]} {escape(r["notes"][lang]["title"])}' for r in releases[:2])
    else:
        body = f'''<section class="narrow policy"><h1>{t["privacy"]}</h1>
          <p>{s[3]}</p><p>{t["policy"]}</p><a href="https://privacy.microsoft.com/privacystatement">Microsoft · {t["privacy"]} ↗</a></section>'''
        desc = s[3]
    schema = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'MailArchive Pro',
              'url': HOST + home, 'inLanguage': lang, 'operatingSystem': 'Windows 10 1809+ x64, Windows 11 x64',
              'applicationCategory': 'UtilitiesApplication', 'downloadUrl': STORE, 'screenshot': HOST + image,
              'description': strings[lang]['lead'], 'releaseNotes': HOST + url(lang, 'changes'),
              'author': {'@type': 'Person', 'name': 'Kirin Huang'},
              'offers': [{'@type': 'Offer', 'name': strings[lang][k], 'priceCurrency': 'USD', 'price': p,
                          'url': HOST + url(lang, 'pricing')} for k, p in [('free', '0'), ('paid', PRICE[3:])]]}
    if page == 'faq':
        schema = {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': lang,
                  'mainEntity': [{'@type': 'Question', 'name': strings[lang][key], 'acceptedAnswer':
                                 {'@type': 'Answer', 'text': unescape(answer)}} for key, answer in faq.items()]}
    if page == 'messages':
        desc = joiner.join((t['freeFiles'], desc))
    if len(desc) > 190:
        desc = desc[:185].rsplit(' ', 1)[0] + '…'
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{HOST}{path}">
{alternate}<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{HOST}{image}"><meta property="og:url" content="{HOST}{path}">
<meta name="theme-color" content="#060913"><link rel="icon" href="/assets/icon.png">
<link rel="preload" href="/assets/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=changelog127"><script defer src="/assets/site.js?v=holiday26"></script>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head><body class="{'home' if page == 'home' else 'guide' if page in guides else 'info'}" data-start="{HOLIDAY_START}" data-end="{HOLIDAY_END}" data-sale="{HOLIDAY_PRICE}"><div class="sky" aria-hidden="true"><canvas></canvas></div>
{header}<main>{holiday}{body}</main>{footer}</body></html>'''


def build():
    files = {VERIFICATION: f'google-site-verification: {VERIFICATION}'}
    links = []
    for lang in strings:
        for page in routes:
            path = url(lang, page)
            files[path[1:] + 'index.html'] = render(lang, page)
            links.append(f'<url><loc>{HOST}{path}</loc></url>')
        for n in range(1, len(media[lang]['captions']) + 1):
            key = f'assets/{lang}-{n}.webp'
            files[key] = (ROOT / key).read_bytes()
    for name in ('site.css', 'site.js', 'gift.svg', 'icon.png', 'inter.woff2', 'Inter-LICENSE.txt'):
        files['assets/' + name] = (ROOT / 'assets' / name).read_bytes()
    files['robots.txt'] = f'User-agent: *\nAllow: /\nSitemap: {HOST}/sitemap.xml\n'
    files['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(links) + '\n</urlset>'
    files['404.html'] = '<!doctype html><html lang="en"><meta charset="utf-8"><title>404 | MailArchive Pro</title><link rel="stylesheet" href="/assets/site.css"><main class="narrow"><h1>404</h1><a href="/">MailArchive Pro →</a></main></html>'
    DEST.mkdir(exist_ok=True, parents=True)
    ARCHIVE.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(ARCHIVE, 'w', zipfile.ZIP_DEFLATED) as archive:
        for key, content in files.items():
            dest = DEST / key
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(content.encode() if isinstance(content, str) else content)
            archive.write(dest, key)
    print(len(links), 'pages:', ARCHIVE)


if __name__ == '__main__':
    build()
