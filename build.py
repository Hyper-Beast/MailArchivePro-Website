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
demos = load('demo.json')
assert len(strings) == 10 and strings.keys() == store.keys() == media.keys() == demos.keys()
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
free_keys = ('freeReading', 'freeConvert', 'freePst', 'freeRepair')
free_pages = ('ost', 'convert', 'pstTools', 'repair')
unlimited_features = ('archiveReading', 'fileReading', 'convert', 'pstTools', 'repair', 'attachmentScan')
# Keep the comparison and its numbered explanations in the same order.
allowances = (
    ('export', 'mailLimit', 'mailRule'),
    ('attachmentSave', 'attachmentLimit', 'attachmentRule'),
    ('MCP', 'operations', 'aiRule'),
    ('multi', 'sourceLimit', 'multiRule'),
)
tool_groups = {
    'archiveReading': ('find_mailboxes', 'get_mailbox_info', 'list_folders', 'search_messages',
                       'get_results', 'get_message'),
    'attachments': ('search_attachments', 'find_duplicate_attachments', 'export_attachments'),
    'export': ('export_messages', 'export_manifest'),
    'convert': ('convert_ost_to_pst',),
    'repair': ('check_pst', 'repair_pst'),
    'pstTools': ('split_pst', 'merge_pst'),
    'jobControl': ('get_job_status', 'get_job_report', 'cancel_job'),
}
guides = {
    'ost': ('ost-viewer', 1, 'search', ('qost', 'qorphan', 'qreading')),
    'pst': ('pst-viewer', 5, 'mail', ('qreadPst', 'qoutlook', 'qreading')),
    'convert': ('ost-to-pst', 8, 'swap', ('qconvert', 'qsize')),
    'ai': ('ai-mcp', 16, 'ai', ('qai', 'qmeter')),
    'mailboxes': ('multi-mailbox-search', 11, 'search', ('qmulti', 'qai')),
    'pstTools': ('free-pst-tools', 13, 'file', ('qpst', 'qrepair')),
    'attachments': ('attachment-center', 2, 'link', ('qattachments',)),
    'repair': ('free-pst-repair', 9, 'shield', ('qrepair', 'qrecover')),
    'split': ('pst-splitter', 13, 'file', ('qsplit', 'qreadPst')),
    'merge': ('pst-merger', 14, 'file', ('qmerge', 'qmulti')),
    'orphan': ('orphaned-ost', 1, 'search', ('qorphan', 'qdifference', 'qoffline')),
    'html': ('email-rendering', 5, 'mail', ('qhtml', 'qinline', 'qworkflow')),
    'offline': ('open-ost-offline', 10, 'shield', ('qprepare', 'qoffline', 'qsystem')),
    'compareFiles': ('ost-vs-pst', 1, 'swap', ('qdifference', 'qreadPst', 'qconvert')),
    'messages': ('msg-eml-viewer', 1, 'file', ('qmessages', 'qoffline')),
    'exporting': ('email-export', 6, 'export', ('qpdf', 'qpdfFiles', 'qexport')),
}
# Link to the next useful task instead of repeating the entire catalog on each guide.
related = {
    'ost': ('orphan', 'offline', 'convert'),
    'pst': ('html', 'repair', 'pstTools'),
    'convert': ('orphan', 'compareFiles', 'pst'),
    'ai': ('mailboxes', 'attachments', 'exporting'),
    'mailboxes': ('ost', 'pst', 'ai'),
    'pstTools': ('split', 'merge', 'repair'),
    'attachments': ('html', 'mailboxes', 'exporting'),
    'repair': ('pst', 'split', 'merge'),
    'split': ('pst', 'merge', 'repair'),
    'merge': ('pst', 'split', 'mailboxes'),
    'orphan': ('ost', 'convert', 'offline'),
    'html': ('ost', 'pst', 'exporting'),
    'offline': ('ost', 'orphan', 'pst'),
    'compareFiles': ('ost', 'pst', 'convert'),
    'messages': ('html', 'attachments', 'exporting'),
    'exporting': ('html', 'messages', 'attachments'),
}
assert guides.keys() == related.keys()
routes = {'home': '', **{k: v[0] for k, v in guides.items()},
          'pricing': 'pricing', 'faq': 'faq', 'changes': 'changelog', 'privacy': 'privacy'}
icons = {
    'ai': 'M10 3 Q10 11 2 12 Q10 13 10 21 Q11 13 18 12 Q11 11 10 3Z M19 2v6m-3-3h6M19 16v5m-2.5-2.5h5',
    'copy': 'M9 9H20V21H9Z M15 6V3H4V15H6',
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


def numbered_rules(t):
    return '\n'.join(f'{i}. {t["aiSearch" if label == "MCP" else label]} — {t[key]}'
                     for i, (label, _, key) in enumerate(allowances, 1))


def conversation(lang):
    sample = demos[lang]
    d = {k: escape(v) for k, v in sample.items() if k != 'subjects'}
    titles = list(map(escape, sample['subjects']))
    answer = d['answer'].format(quote=f'<b>{titles[0]}</b>')
    subjects = ''.join(f'<li data-at="{2000+i*400}">{icon("mail")}<span>{subject}</span></li>'
                       for i, subject in enumerate(titles))
    return f'''<figure id="ai-demo" class="conversation" aria-labelledby="demo-title">
      <div class="chat">
        <div class="chat-bar"><b id="demo-title">{d["title"]}</b>
          <button hidden type="button" data-pause="{d["pause"]}" data-resume="{d["resume"]}" data-replay="{d["replay"]}"></button>
        </div>
        <div class="chat-flow">
          <div class="ask">{d["ask"]}<span class="mail-path">{icon("file")}D:\\Mail\\sample.ost</span></div>
          <div class="reply">
            <span aria-hidden="true" data-until="1450">{d["searching"]}</span>
            <div data-at="1600">{d["result"]}</div><ol>{subjects}</ol>
          </div>
          <div class="ask" data-at="4600">{d["follow"]}</div>
          <div class="reply">
            <span aria-hidden="true" data-start="5100" data-until="6450">{d["reading"]}</span>
            <div data-at="6600" class="answer">{answer}</div>
            <div class="quote-line" data-at="7050">{d["item"]} <strong>{d["price"]}</strong></div>
            <div class="quote-detail" data-at="7500">{d["detail"]}</div>
            <div data-at="7950" class="source">{d["source"]}{icon("file")}<span>QT-1104.pdf</span></div>
          </div>
        </div>
      </div>
      <figcaption>{d["note"]}</figcaption>
    </figure>'''


def prompt_panel(t, lang):
    tools_label = t['allAiTools'].format(count=sum(map(len, tool_groups.values())))
    examples = [('find', ('search_attachments', 'get_results')),
                ('compare', ('search_messages', 'get_message')),
                ('save', ('find_duplicate_attachments', 'export_attachments', 'get_job_report'))]
    tabs, samples = [], []
    for n, (name, chain) in enumerate(examples, 1):
        tabs.append(f'<button aria-controls="prompt-{n}" aria-pressed="{str(n == 1).lower()}">{t[name]}</button>')
        calls = ''.join(f'<code>{fn}</code>' for fn in chain)
        samples.append(f'''<div class="sample" id="prompt-{n}">
          <blockquote>{t[f"prompt{n}"]}</blockquote>
          <div class="trace"><span>{t["aiSearch"]}</span>{calls}</div></div>''')
    return f'''<div class="examples">
      <div class="sample-bar"><b>{icon('ai')}{t['examples']}</b>
        <div class="choices" hidden>{''.join(tabs)}</div></div>
      <p class="examples-hint"><b>{t['examplesLead']}</b> {t['examplesHint']}</p>
      {''.join(samples)}
      <div class="sample-actions">
        <a href="{url(lang, 'ai')}#ai-tools">{tools_label}{icon('arrow')}</a>
        <button class="copy" data-done="{t['copied']}" data-fail="{t['copyFail']}" hidden>
          {icon('copy')}<span aria-live="polite">{t['copy']}</span></button>
      </div></div>'''


samples = ('quote', 'image', 'table', 'thread')
reading_notes = next(r['notes'] for r in releases if r['version'] == '2.0.1.0')


def check_counts(lang):
    # Completed pairs with both review orders, excluding retries and layout-only runs.
    counts = dict(pilot=100, batch=1553, large=7604)
    pairs = sum(counts.values())
    sep = {'fr': '\u202f', 'de': '.', 'it': '.', 'pt': '.', 'es': '\u2009'}.get(lang[:2], ',')
    def number(n):
        return f'{n:,}'.replace(',', sep)
    return {k: number(v) for k, v in dict(counts, pairs=pairs, checks=2*pairs, regression=6066).items()}


def render_checks(lang, t, compact=False):
    counts = check_counts(lang)
    stats = f'''<dl class="check-counts">
      <div><dt>{t['renderPairs']}</dt><dd>{counts["pairs"]}</dd></div>
      <div><dt>{t['renderChecks']}</dt><dd>{counts["checks"]}</dd></div></dl>'''
    choices, slides = '', ''
    for i, key in enumerate(samples[:1] if compact else samples):
        label = t['render' + key.title()]
        path = f'/assets/reading/{lang}-{key}'
        choices += f'<button aria-pressed="{str(i==0).lower()}" aria-controls="case-{key}">{label}</button>'
        slides += f'''<div id="case-{key}" class="mail-pair" data-case="{key}">
          <div class="ref" data-app="{t['renderClassic']}"><img src="{path}.out.png" alt="{t['renderClassic']} · {label}"></div>
          <div class="pro" data-app="MailArchive Pro"><img src="{path}.pro.png" alt="MailArchive Pro · {label}"></div>
        </div>'''
    tabs = '' if compact else f'<div class="mail-choices" hidden>{choices}</div>'
    side = f'''<button class="together">
        <span class="drag-label">{t["renderSlider"]}</span>
        <span class="both-label">{t["renderBoth"]}</span>
        <span class="side-label">{t["renderView"]}</span></button>'''
    demo = f'''<div class="mail-demo side">
      {tabs}
      <div class="pair-bar" hidden>
        <button data-pos="100">{t['renderClassic']}</button>
        {side}
        <button data-pos="0">MailArchive Pro</button>
      </div>
      <div class="pair-view">{slides}
        <div class="wipe" hidden>
          <input type="range" min="0" max="100" value="68" aria-label="{t['renderDrag']}">
          <span aria-hidden="true">{icon('left')}{icon('right')}</span>
        </div>
      </div>
      <p class="pair-hint" hidden>{t['renderDrag']}</p>
      <noscript>{t['renderClassic']} / MailArchive Pro</noscript>
    </div>'''
    if compact:
        return f'''<section id="reading" class="wrap reading">
          <h2>{t["renderHeadline"]}</h2><p>{t["quoteLine"]}</p>{demo}
          <div class="reading-proof">{stats}
          <a href="{url(lang, 'html')}">{t["renderCompare"]} {icon("arrow")}</a></div></section>'''
    scope = t['renderScope'].format(**counts)
    features = ''.join(f'<li>{escape(line)}</li>' for line in reading_notes[lang]['changes'])
    return f'''{demo}<p class="pair-caption">{t["renderExample"]}</p>
      <section class="method" id="testing">
        <h2>{t["renderMethod"]}</h2>{stats}
        <p>{t["renderProcess"]}</p><p>{scope}</p><p>{t["renderPrivacy"]}</p>
      </section>
      <section class="read-tools"><h2>{t["renderFeatures"]} · 2.0.1</h2><ul>{features}</ul></section>'''


def render(lang, page):
    t = {k: escape(v) for k, v in strings[lang].items()}
    _, embedded, _, pdf = map(escape, reading_notes[lang]['changes'])
    s = {k: escape(v) for k, v in store[lang].items()}
    t['mailboxesSummary'] = s['reading']
    t['pstToolsSummary'] = t['freePst']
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
    cta = f'<a class="btn primary" {store_link}>{icon("windows")}{t["freeGet"]}</a>'
    github_icon = '<svg aria-hidden="true" class="github" viewBox="0 0 24 24"><path d="M12 .5a12 12 0 0 0-3.79 23.39c.6.11.82-.26.82-.58v-2.24c-3.34.73-4.04-1.42-4.04-1.42-.55-1.39-1.34-1.76-1.34-1.76-1.09-.75.08-.73.08-.73 1.21.09 1.84 1.24 1.84 1.24 1.07 1.84 2.81 1.31 3.5 1 .11-.78.42-1.31.76-1.61-2.67-.3-5.47-1.34-5.47-5.94 0-1.31.47-2.38 1.24-3.22-.12-.3-.54-1.52.12-3.18 0 0 1.01-.32 3.3 1.23a11.5 11.5 0 0 1 6 0c2.29-1.55 3.3-1.23 3.3-1.23.66 1.66.24 2.88.12 3.18.77.84 1.24 1.91 1.24 3.22 0 4.61-2.81 5.63-5.49 5.93.43.37.82 1.11.82 2.24v3.3c0 .32.22.7.83.58A12 12 0 0 0 12 .5Z"/></svg>'
    nav = f'''<a class="nav-mcp" href="{url(lang, 'ai')}" title="{t['ai']}">{t["aiSearch"]}</a>
      <a href="{home}#features">{t["features"]}</a>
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
    first = guides[page][1] if page in guides else 5
    order = list(dict.fromkeys([first, 11, 12, 16, 1, 13, 14, 15, *range(2, len(captions)+1)]))
    assert set(order) == set(range(1, len(captions)+1))
    image = f'/assets/{lang}-{first}.webp'
    dots = ''.join(f'<button data-image="/assets/{lang}-{n}.webp" aria-label="{captions[n-1]}" aria-pressed="{str(n == first).lower()}"></button>' for n in order)
    arrows = ''.join(f'<button class="round {k}" aria-label="{t[k]}">{icon(direction)}</button>'
                     for k, direction in [('previous', 'left'), ('next', 'right')])
    gallery = f'''<figure id="screenshots" aria-label="{t["shots"]}">
       <div class="stage">{arrows}<button class="frame" id="show" aria-label="{t["zoom"]}">
       <img class="shot" src="{image}" width="1600" height="900" fetchpriority="high" alt="{captions[first-1]}"><span>{icon('expand')}</span></button></div>
       <div class="dots">{dots}</div><figcaption aria-live="polite"><b>1 / {len(order)}</b> <span>{captions[first-1]}</span></figcaption>
       <dialog aria-label="{t["shots"]}"><button class="round close" aria-label="{t["close"]}">{icon("close")}</button>
       <div class="viewport"><img alt=""></div>{arrows}<span class="counter"></span></dialog></figure>'''

    def heading(text):
        return f'<h2>{text}</h2>' if page == 'home' else f'<h1>{text}</h1>'

    labels = {**t, 'MCP': t['aiSearch']}
    rows = ''.join(f'<tr data-feature="{key}"><th scope="row">{labels[key]}</th>'
                   f'<td class="free-unlimited">{t["freeUnlimited"]}</td>'
                   f'<td class="included"><span role="img" aria-label="{t["sameAsFree"]}">✓</span></td></tr>'
                   for key in unlimited_features)
    items = ''
    for key, limit, rule in allowances:
        formats = ' · MSG / EML / PDF' if key == 'export' else ''
        help_text = ''
        if key == 'MCP':
            help_text = (f'<button class="ai-info" aria-label="{labels[key]}" aria-expanded="false" '
                         f'aria-controls="ai-fees" aria-describedby="ai-fees">i</button>'
                         f'<span id="ai-fees" hidden>{t["aiFees"]}</span>')
        rows += (f'<tr data-feature="{key}"><th scope="row"><span>{labels[key]}{formats}</span>{help_text}</th>'
                 f'<td>{t[limit]}</td><td class="paid-unlimited">{t["unlimited"]}</td></tr>')
        items += f'<li><div><b>{labels[key]}</b><span>{t[rule]}</span></div></li>'
    rules = f'''<div class="allowances"><p>{t["scope"]}</p>
        <ol class="rules">{items}</ol><p class="purchase">{s["purchase"]}</p></div>'''
    joiner = '' if lang.startswith(('zh-', 'ja-')) else ' '
    facts = ''.join(f'<li>{icon("shield")}<a href="{url(lang, key)}">{t[k]}</a></li>'
                    for k, key in zip(free_keys, free_pages))
    desktop = f'<section id="free-desktop" class="wrap desktop"><h2>{t["freeLabel"]}</h2><ul>{facts}</ul></section>'
    terms = '\n\n'.join((s['reading'], t['scope'], numbered_rules(t), s['purchase']))
    privacy_notice = f'<div class="data-note"><b>{t["localData"]}</b><p>{t["aiData"]}</p></div>'
    offline = '\n\n'.join((s['offline'], t['aiData'], t['permission']))
    intro = f'<span class="edition">MailArchive Pro 2.0 · {t["aiSearch"]}</span>'
    limit_question = f'<h2 class="limit-question">{t["qreading"]}</h2>' if page == 'pricing' else ''
    price = f'''<section class="narrow pricing">{heading(t["pricing"])}{limit_question}
      <p>{t["readingAnswer"] if page == "pricing" else s["reading"]}</p><div class="comparison"><table><thead><tr><th>{t["features"]}</th>
      <th>{t["free"]}<strong>US$0</strong></th><th>{t["paid"]}
      <span class="deal" hidden><span>{t["saleBadge"]}
        <time class="offer-end" datetime="{HOLIDAY_END}" data-label="{t["holidayEnd"]}"></time>
      </span><del>{PRICE}</del></span>
      <strong class="lifetime">{PRICE}</strong><small>{t["holidayPlan"]}</small></th></tr></thead>
      <tbody>{rows}</tbody></table></div>{rules}
      <p class="note" data-holiday="{t["holidayNote"]}">{t["note"]}</p>
      <a class="btn primary" {store_link}>{icon("windows")}{t["freeGet"]}</a>
      <p class="install-note">{t["inApp"]}</p></section>'''
    faq = {
        'qcost': terms,
        'qsystem': t['system'],
        'qreading': t['readingAnswer'],
        'qworkflow': t['workflowAnswer'],
        'qfree': '\n'.join(t[k] for k in free_keys),
        'qreadPst': t['openPst'] + ' ' + t['freeReading'],
        'qorphan': t['orphanAnswer'],
        'qhtml': t['htmlAnswer'],
        'qsize': t['sizeAnswer'],
        'qsplit': t['splitAnswer'],
        'qmerge': t['mergeAnswer'],
        'qprepare': t['offlineAnswer'],
        'qdifference': t['compareFilesAnswer'],
        'qai': joiner.join((s['ai'], t['aiSummary'], t['aiFees'])) + '\n\n' + t['localData'] + ' ' + t['aiData'],
        'qmeter': t['metering'],
        'qpst': t['freePst'] + ' ' + t['pstSteps'],
        'qmulti': t['multiSteps'],
        'qattachments': t['openAttachments'] + ' ' + t['attachmentRule'],
        'qost': t['openOst'] + ' ' + t['specialOst'],
        'qconvert': t['freeConvert'] + ' ' + t['convertSummary'],
        'qrepair': t['freeRepair'] + ' ' + t['specialRepair'],
        'qrecover': s['pst'],
        'qoutlook': s['viewer'],
        'qmessages': joiner.join((t['freeReading'], t['openMessage'])),
        'qpdf': t['savePdf'] + ' ' + pdf,
        'qpdfFiles': t['pdfFilesAnswer'],
        'qexport': s['export'] + ' ' + s['folder'] + ' ' + t['mailRule'],
        'qoffline': offline,
    }
    answers = ''.join(f'<details id="{q}"><summary>{t[q]}{icon("down")}</summary><p>{a}</p></details>' for q, a in faq.items())
    questions = f'<section class="narrow faq">{heading(t["questions"])}{answers}</section>'
    cards = ''
    def guide_title(key):
        return t.get(key + 'Title', t[key])

    for k in related.get(page, guides):
        cards += f'''<a href="{url(lang,k)}"><div>{icon(guides[k][2])}{icon("arrow")}</div>
          <h3>{guide_title(k)}</h3><p>{t[k+"Summary"]}</p></a>'''
    tools = f'<section id="features" class="wrap tools"><h2>{t["tools"]}</h2><div class="cards">{cards}</div></section>'
    title = f'{t[page]} | MailArchive Pro'
    desc = t['viewerMeta']
    if page == 'home':
        title = f'{t["pageTitle"]} | MailArchive Pro'
        highlights = ''.join(f'<li><a href="{url(lang,k)}">{t[k+"Benefit"]}</a></li>'
                             for k in ('convert', 'pstTools', 'offline'))
        body = f'''<div class="hero wrap"><span class="edition">MailArchive Pro 2.0 · Windows 10 / 11</span>
          <h1>{t["viewerPrefix"]}<em>{t["viewerName"]}</em>{t["viewerSuffix"]}</h1>
          <div class="sub">{t["viewerLayout"]}<span>{t["noOutlook"]}</span></div>
          <p>{t["viewerIntro"]}</p>
          <div class="buttons">{cta}<a class="btn secondary" href="#ai-demo">{icon("ai")}{t["watchAI"]}</a></div>
          <ul class="highlights">{highlights}</ul></div>
          <div class="wrap showcase">{gallery}</div>{render_checks(lang,t,True)}{desktop}
          <section class="wrap demo-block"><h2>{t["title"]}{t["accent"]}</h2><p>{t["lead"]}</p>
          {conversation(lang)}
          <details class="more-prompts"><summary>{t['examples']}{icon('down')}</summary>{prompt_panel(t, lang)}</details>
          {privacy_notice}</section>
          {tools}{price}{questions}'''
    elif page == 'ai':
        desc = t['aiSummary']
        groups = ''
        for key, names in tool_groups.items():
            tags = ''.join(f'<code>{name}</code>' for name in names)
            groups += f'<dt>{t.get(key, key)}</dt><dd>{tags}</dd>'
        body = f'''<article class="wrap ai-guide">{intro}<h1>{t["ai"]}</h1>
          <p>{t["aiSummary"]}</p>{conversation(lang)}{cta}
          <div class="narrow"><h2>{t["qai"]}</h2>
          <p>{s["ai"]}</p><p>{t["setup"]}</p></div>{privacy_notice}
          {prompt_panel(t, lang)}{gallery}
          <div class="narrow"><h2>{t["privacy"]}</h2><p>{t["permission"]}</p>
          <a href="{url(lang,'privacy')}">{t["privacy"]} →</a>
          <h2>{t["qmeter"]}</h2><p>{t["metering"]}</p><p>{t["aiFees"]}</p>{rules}
          <a href="{url(lang,'pricing')}">{t["pricing"]} →</a>
          <h2 id="ai-tools">mailarchive_pro · MCP</h2><dl class="tool-list">{groups}</dl></div></article>
          {desktop}{tools}'''
    elif page in guides:
        title = f'{guide_title(page)} | MailArchive Pro'
        desc = t[page + 'Summary']
        extra = {
            'qconvert': ('convert', [t['specialConvert'], s['convert']]),
            'qost': ('search', [s['search'], t['specialOst']]),
            'qreadPst': ('read', [t['specialPst'], s['contacts']]),
            'qinline': ('attachments', [t['attachmentRule']]),
            'qprepare': ('qost', [t['openOst']]),
            'qsplit': ('freeLabel', [t['freePst']]),
            'qmerge': ('freeLabel', [t['freePst']]),
            'qmessages': ('read', [s['message'], embedded]),
            'qattachments': ('attachments', [s['filters'], embedded, t['attachmentRule']]),
        }
        # This question refers to the example image on the HTML guide only.
        guide_answers = {**faq, 'qinline': t['htmlExample'], 'qost': t['openOst'],
                         'qpdf': t['savePdf'], 'qattachments': t['openAttachments']}
        if page == 'convert':
            guide_answers['qconvert'] = t['freeConvert']
        sections = ''
        lead_answer = ''
        for i, q in enumerate(guides[page][3]):
            subheading, details = extra.get(q, (None, []))
            paragraphs = [guide_answers[q], *details]
            if q == 'qconvert':
                paragraphs = [p.replace('OST2PST', '<a href="https://github.com/Hyper-Beast/OST2PST">OST2PST</a>') for p in paragraphs]
            if page != 'html' and i == 0:
                lead_answer = f'<div class="quick-answer" id="{q}"><h2>{t[q]}</h2><p>{paragraphs.pop(0)}</p></div>'
                if subheading:
                    sections += f'<h2>{t[subheading]}</h2>'
            else:
                sections += f'<h2 id="{q}">{t[q]}</h2>'
            sections += ''.join(f'<p>{p}</p>' for p in paragraphs)
        if page in ('exporting', 'attachments'):
            sections += f'<p>{t["freeReading"]}</p>'
        visual = (render_checks(lang, t) if page == 'html' else '') + gallery
        body = f'''<article class="wrap"><h1>{guide_title(page)}</h1><p>{desc}</p>{cta}{lead_answer}{visual}
          <div class="narrow">{sections}
          <a href="{url(lang,"pricing")}">{t["pricing"]} →</a></div></article>{tools}'''
    elif page == 'pricing':
        body, desc = price + desktop, t['readingAnswer']
    elif page == 'faq':
        body, desc = questions + tools, t['faqMeta']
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
          {privacy_notice}<p>{s["offline"]}</p><h2>{t["aiSearch"]} (MCP)</h2><p>{t["permission"]}</p>
          <p>{t["history"]}</p>
          <p>{t["policy"]}</p><a href="https://privacy.microsoft.com/privacystatement">Microsoft · {t["privacy"]} ↗</a></section>'''
        desc = t['localData'] + ' ' + t['aiData']
    if page == 'messages':
        desc = joiner.join((t['freeReading'], desc))
    description = unescape(desc)
    if len(description) > 190:
        description = description[:185].rsplit(' ', 1)[0] + '…'
    desc = escape(description)
    app_id = HOST + '/#software'
    schema = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', '@id': app_id, 'name': 'MailArchive Pro',
              'url': HOST + home, 'inLanguage': lang, 'operatingSystem': 'Windows 10 1809+ x64, Windows 11 x64',
              'applicationCategory': 'UtilitiesApplication', 'downloadUrl': STORE, 'screenshot': HOST + image,
              'description': description,
              'releaseNotes': HOST + url(lang, 'changes'),
              'softwareVersion': releases[0]['version'],
              'featureList': [strings[lang][k] for k in free_keys] +
                             [strings[lang]['aiSummary'], store[lang]['reading'], strings[lang]['scope']] +
                             [strings[lang][key] for _, _, key in allowances],
              'author': {'@type': 'Person', 'name': 'Kirin Huang'},
              'offers': [{'@type': 'Offer', 'name': strings[lang][k], 'priceCurrency': 'USD', 'price': p,
                          'url': HOST + url(lang, 'pricing')} for k, p in [('free', '0'), ('paid', PRICE[3:])]]}
    app_offers = schema['offers']
    if page != 'home':
        schema = {'@context': 'https://schema.org', '@type': 'WebPage', 'inLanguage': lang,
                  'url': HOST + path, 'name': unescape(title), 'description': description,
                  'about': {'@id': app_id, '@type': 'SoftwareApplication', 'name': 'MailArchive Pro'},
                  'isPartOf': {'@type': 'WebSite', 'name': 'MailArchive Pro', 'url': HOST + home}}
        if page == 'pricing':
            schema['about']['offers'] = app_offers
        elif page == 'faq':
            schema['@type'] = 'FAQPage'
            schema['mainEntity'] = [
                {'@type': 'Question', 'name': strings[lang][key], 'url': HOST + path + '#' + key,
                 'acceptedAnswer': {'@type': 'Answer', 'text': unescape(answer)}}
                for key, answer in faq.items()]
        elif page in guides:
            schema['primaryImageOfPage'] = HOST + image
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{HOST}{path}">
<link rel="alternate" type="text/plain" href="{home}llms.txt">
{alternate}<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{HOST}{image}"><meta property="og:url" content="{HOST}{path}">
<meta name="theme-color" content="#060913"><link rel="icon" href="/assets/icon.png">
<link rel="preload" href="/assets/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=quote201"><script defer src="/assets/site.js?v=quote201"></script>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head><body class="{'home' if page == 'home' else 'guide' if page in guides else 'info'}" data-start="{HOLIDAY_START}" data-end="{HOLIDAY_END}" data-sale="{HOLIDAY_PRICE}"><div class="sky" aria-hidden="true"><canvas></canvas></div>
{header}<main>{body}</main>{footer}</body></html>'''


def brief(lang):
    """A crawlable summary using the same localized terms as the HTML and JSON-LD."""
    t, s = strings[lang], store[lang]
    lines = ['# MailArchive Pro ' + releases[0]['version'], '', '> ' + t['viewerMeta'], '',
             t['system'], '', t['qreading'], t['readingAnswer'], '', '## ' + t['freeLabel'], '']
    lines.extend('- ' + t[k] for k in free_keys)
    counts = check_counts(lang)
    lines.extend(['', '## ' + t['renderFeatures'] + ' · 2.0.1', '', t['renderPrivacy']])
    lines.extend('- ' + note for note in reading_notes[lang]['changes'])
    lines.extend(['', f'[{t["renderMethod"]}]({HOST}{url(lang,"html")}#testing)',
                  t['testLine'].format(**counts), t['renderScope'].format(**counts)])
    for key, question, answer in (
        ('ost','qost','openOst'), ('orphan','qorphan','orphanAnswer'), ('pst','qreadPst','openPst'),
        ('html','qhtml','htmlAnswer'), ('html','qworkflow','workflowAnswer'),
        ('offline','qprepare','offlineAnswer'), ('convert','qsize','sizeAnswer'),
        ('exporting','qpdf','savePdf'), ('exporting','qpdfFiles','pdfFilesAnswer')):
        lines.extend(['', f'[{t[question]}]({HOST}{url(lang,key)}#{question})', t[answer]])
    lines.extend(['', '## ' + t['pricing'], '', t['qcost'], '', s['reading'], '', t['scope'], '', numbered_rules(t), '', s['purchase'],
                  '', '## ' + t['ai'], '', t['aiSummary'], '', t['metering'], '', t['aiFees'],
                  '', t['localData'], '', t['aiData'], '', t['permission'],
                  '', '## ' + t['features'], ''])
    lines.extend(f'- [{t.get(key+"Title", t[key])}]({HOST}{url(lang, key)})' for key in routes)
    lines.append('- [Microsoft Store](' + STORE + ')')
    lines.extend(['', '## Languages', ''])
    lines.extend(f'- [{strings[locale]["name"]}]({HOST}{url(locale)}llms.txt)' for locale in strings)
    return '\n'.join(lines) + '\n'


def build():
    files = {VERIFICATION: f'google-site-verification: {VERIFICATION}'}
    links = []
    for lang in strings:
        files[url(lang)[1:] + 'llms.txt'] = brief(lang)
        for sample in samples:
            for app in ('out', 'pro'):
                key = f'assets/reading/{lang}-{sample}.{app}.png'
                files[key] = (ROOT / key).read_bytes()
        for page in routes:
            path = url(lang, page)
            files[path[1:] + 'index.html'] = render(lang, page)
            links.append(f'<url><loc>{HOST}{path}</loc></url>')
        for n in range(1, len(media[lang]['captions']) + 1):
            key = f'assets/{lang}-{n}.webp'
            files[key] = (ROOT / key).read_bytes()
    for name in ('site.css', 'site.js', 'icon.png', 'inter.woff2', 'Inter-LICENSE.txt'):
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
