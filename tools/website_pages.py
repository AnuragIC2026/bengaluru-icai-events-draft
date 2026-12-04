# ---------- inner pages (merged into build_website.py at the #@@PAGES@@ marker) ----------
C = json.loads((ROOT / 'tools' / 'website_content.json').read_text())
EN, EM = chr(0x2013), chr(0x2014)


def clean(t):
    """No long dashes anywhere: number ranges become 'to', everything else a plain hyphen."""
    t = str(t)
    t = re.sub(r'(\d)\s*[' + EN + EM + r']\s*(\d)', r'\1 to \2', t)
    t = re.sub(r'\s*[' + EN + EM + r']\s*$', ' to date', t)
    t = re.sub(r'\s*[' + EN + EM + r']\s*', ' - ', t)
    t = re.sub(r'\s+([,.;:!?)])', r'\1', t)
    t = re.sub(r'([(\u201c])\s+', r'\1', t)
    t = re.sub(r'\s+(\u201d)', r'\1', t)
    return t


def inline(t):
    """Escape text, then turn [label](url) into links."""
    out, pos = [], 0
    for m in re.finditer(r'\[([^\]]+)\]\(([^)\s]+)\)', t):
        out.append(e(clean(t[pos:m.start()])))
        href = m.group(2)
        if href.startswith(('null', '#')):
            out.append(e(clean(m.group(1))))
        else:
            out.append(f'<a href="{e(fix_link(href))}">{e(clean(m.group(1)))}</a>')
        pos = m.end()
    out.append(e(clean(t[pos:])))
    html_out = ''.join(out).strip()
    return re.sub(r'(</a>)\s+([,.;:!?)])', r'\1\2', html_out)


LINKS = {'https://bangaloreicai.org/home/privacy_policy': 'privacy-policy.html', 'https://bangaloreicai.org/home/cancellation_policy': 'cancellation-policy.html',
         'https://bangaloreicai.org/home/refund_policy': 'refund-policy.html', 'https://bangaloreicai.org/home/epayments': 'payment-terms.html',
         'https://bangaloreicai.org/student/training': 'itt.html', 'https://bangaloreicai.org/student/aitTraining': 'advanced-itt.html',
         'https://bangaloreicai.org/student/results': 'itt-results.html', 'https://bangaloreicai.org/student/certificate': 'itt-certificate.html',
         'https://bangaloreicai.org/student/aitregistration': 'ait-registration.html'}


def fix_link(h):
    return LINKS.get(h, h)


def md(text):
    """Render the plain text outline of a reference section as HTML."""
    lines = [l.rstrip() for l in text.split('\n')]
    html_out, lst, table = [], [], []

    def flush():
        nonlocal lst, table
        if lst:
            html_out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in lst) + '</ul>')
            lst = []
        if table:
            head_row, *rows = table
            th = ''.join(f'<th scope="col">{inline(c)}</th>' for c in head_row)
            body = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows)
            html_out.append(f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>')
            table = []
    k = 0
    while k < len(lines):
        l = lines[k].strip()
        k += 1
        if not l or l.startswith(('=== section', '[btn:', '[label', '[field', '[iframe')):
            continue
        if l.startswith('|'):
            if lst:
                flush()
            table.append([c.strip() for c in l.strip('|').split('|')])
            continue
        if table:
            flush()
        if l == '-':
            if k < len(lines):
                lst.append(inline(lines[k].strip()))
                k += 1
            continue
        if l.startswith('- '):
            lst.append(inline(l[2:]))
            continue
        flush()
        if l.startswith('### '):
            html_out.append(f'<h3>{inline(l[4:])}</h3>')
        elif l.startswith('## '):
            html_out.append(f'<h2>{inline(l[3:])}</h2>')
        elif l.startswith('# '):
            continue
        else:
            html_out.append(f'<p>{inline(l)}</p>')
    flush()
    return '\n'.join(html_out)


def cut(raw, start, end=None):
    """Text of a reference page between two markers (start included)."""
    i = raw.index(start)
    j = raw.index(end, i + len(start)) if end else len(raw)
    return raw[i:j]


def iframes(raw):
    return re.findall(r'\[iframe ([^\]]+)\]', raw)


MAP_VN = iframes(C['raw_contact_us'])[0]
MAP_BG = [u for u in iframes(C['branch_contact_raw']) if '3888.49' in u][0]
MAP_RC = [u for u in iframes(C['raw_advanced_itt']) if '5335.24' in u][0]

# Section navigation shown beside inner pages
GROUPS = {
    'about': ('About the branch', [('About the branch', 'about.html'), ('Managing Committee', 'committee.html'), ('Roll of Honour', 'roll-of-honour.html'),
                                   ("Chairperson's desk", 'chairperson.html'), ('Media corner', 'media.html'), ('Gallery', 'gallery.html')]),
    'members': ('For members', [('Members events', 'member-events.html'), ('Management Development', 'mdp.html'), ('Finance for Non-Finance Executives', 'fnfe.html'),
                                ('Member courses', 'member-courses.html'), ('E-payment terms', 'payment-terms.html'), ('Privacy policy', 'privacy-policy.html'),
                                ('Cancellation policy', 'cancellation-policy.html'), ('Refund policy', 'refund-policy.html')]),
    'sicasa': ('SICASA', [('About SICASA', 'sicasa.html'), ("Chairman's message", 'sicasa-message.html'), ('SICASA newsletters', 'sicasa-newsletters.html'),
                          ('Students events', 'student-events.html')]),
    'itt': ('IT Training (ITT)', [('About the course', 'itt.html'), ('Registration', 'itt-registration.html'), ('Results', 'itt-results.html'),
                                  ('Certificate', 'itt-certificate.html'), ('Module test and exam', 'itt-module-test.html')]),
    'ait': ('Advanced ITT', [('About the course', 'advanced-itt.html'), ('Registration', 'ait-registration.html'), ('Re-test', 'ait-retest.html'),
                             ('Certificate', 'ait-certificate.html')]),
    'courses': ('Student courses', [('IT Training (ITT)', 'itt.html'), ('Advanced ITT', 'advanced-itt.html'), ('Orientation Course', 'orientation.html'),
                                    ('GMCS I and II', 'gmcs.html')]),
    'library': ('Library', [('Branch newsletters', 'newsletters.html'), ('SICASA newsletters', 'sicasa-newsletters.html'), ('Background materials', 'background-materials.html'),
                            ('Annual reports', 'annual-reports.html'), ('Activity reports', 'activity-reports.html'), ('ICAI Tube', 'icai-tube.html'), ('Live TV', 'live-tv.html')]),
    'contact': ('Contact', [('Contact us', 'contact.html'), ('Branch contacts', 'branch-contacts.html')]),
}

HELPCARD = f'''<div class="card help-card"><h3>Need help?</h3><ul class="helpl">
  <li><a href="tel:+918043944868">{ic("phone")}080 4394 4868 / 876</a></li>
  <li><a href="mailto:bengaluru@icai.org">{ic("mail")}bengaluru@icai.org</a></li>
  <li><a href="branch-contacts.html">{ic("users")}Branch contacts</a></li>
</ul></div>'''


def subnav(group, current):
    title, items = GROUPS[group]
    li = ''.join(f'<li><a href="{h}"{" aria-current=page" if h == current else ""}>{e(t)}{ic("right")}</a></li>' for t, h in items)
    return f'<nav class="card subnav" aria-label="{e(title)}"><h3>{e(title)}</h3><ul>{li}</ul></nav>'


def hero(title, crumbs, intro, kick='', ctas=(), tone='indigo', art=''):
    trail = '<a href="index.html">Home</a>' + ''.join(
        f'<span aria-hidden="true">/</span>' + (f'<a href="{h}">{e(t)}</a>' if h else f'<span>{e(t)}</span>') for t, h in crumbs)
    btns = ''.join(f'<a class="btn {"btn-grad" if i == 0 else "btn-glass"}" href="{e(h)}">{e(t)}</a>' for i, (t, h) in enumerate(ctas))
    return f'''<div class="band t-{tone}{" has-art" if art else ""}"><div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div><div class="grid-bg" aria-hidden="true"></div>
<div class="wrap"><div class="band-in"><div><nav class="crumbs" aria-label="Breadcrumb">{trail}</nav>
{f'<span class="s-kick">{e(kick)}</span>' if kick else ''}<h1>{e(title)}</h1><p>{e(intro)}</p>{f'<div class="s-btns">{btns}</div>' if btns else ''}</div>{art}</div></div></div>'''


def layout(main, group, current, extra_side=''):
    if '<h2' not in main.split('<aside')[0]:
        main = f'<h2 class="sr-only">{e(next((t for t, h in GROUPS[group][1] if h == current), "Details"))}</h2>' + main
    return f'''<section class="inner"><div class="wrap with-side"><div class="main-col">{main}</div>
<aside class="side-col">{subnav(group, current)}{extra_side}{HELPCARD}</aside></div></section>'''


def facts(items):
    return '<ul class="kfacts">' + ''.join(f'<li><span>{e(a)}</span><b>{e(b)}</b></li>' for a, b in items) + '</ul>'


def ctas(*items):
    return '<div class="act-row">' + ''.join(f'<a class="btn {"btn-primary" if i == 0 else "btn-ghost"}" href="{e(h)}">{e(t)}</a>' for i, (t, h) in enumerate(items)) + '</div>'


def note(text, tone=''):
    return f'<div class="callout {tone}">{ic("help")}<div>{text}</div></div>'


def figimg(im, alt, cls='', lazy=True):
    return f'<img class="{cls}" src="{im["src"]}" alt="{e(alt)}" width="{im["w"]}" height="{im["h"]}"{" loading=lazy" if lazy else ""} decoding="async">'


# ---------- About ----------
OB_PHOTOS = {'Kavitha Paramesh': {'src': 'img/kavitha-paramesh.jpg', 'w': 560, 'h': 700},
             'Tuppad Virupakshappa Muppanna': 'chatgpt-image-jun-30-2026-03_46_18-pm', 'Shripad Hulgol Narayan': 'chatgpt-image-jun-30-2026-03_48_02-pm',
             'Nischal Reniguntla Badarinath': 'chatgpt-image-jun-30-2026-03_50_29-pm', 'Vinod Garg': 'chatgpt-image-jun-30-2026-03_59_07-pm',
             'Shree Raksha': 'chatgpt-image-jun-30-2026-03_44_04-pm', 'Chandra Prakash Jain T G T': 'chatgpt-image-jun-30-2026-04_20_40-pm',
             'Raghavendra Hegde': 'chatgpt-image-jun-30-2026-04_35_28-pm'}


def ob_photo(name):
    v = OB_PHOTOS.get(name)
    if isinstance(v, str):
        return {'src': f'img/people/{v}.jpg', 'w': 720, 'h': 588}
    return v


def centres_html(maps=False):
    rows = [('Vasanth Nagar (ICAI Bhawan)', 'ICAI Bhawan, 16/O Millers Tank Bed Area, Vasanth Nagar, Bengaluru 560052', '080 4394 4868', MAP_VN, CENTRES[0][3]),
            ('Basavanagudi (South Centre)', 'Sanjay Towers, 216 Subbarama Chetty Road, Basavanagudi, Bengaluru 560004', '080 2662 1434', MAP_BG, CENTRES[1][3]),
            ('Race Course Road Centre', '29/1 Race Course Road, Gandhi Nagar, Bengaluru 560002', '080 4092 9607', MAP_RC, CENTRES[2][3])]
    out = []
    for n, a, ph, mp, dl in rows:
        tel = '+91' + ph.replace(' ', '')[1:]
        frame = f'<div class="map-frame"><iframe src="{e(mp)}" title="Map of {e(n)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>' if maps else ''
        out.append(f'<div class="centre{" with-map" if maps else ""}">{frame}<span class="pin">{ic("pin")}</span><h3>{e(n)}</h3><p>{e(a)}</p><p><a href="tel:{tel}">{ph}</a></p><a class="more" href="{e(dl)}">Get directions {ic("right")}</a></div>')
    return '<div class="centres">' + ''.join(out) + '</div>'


def about():
    story = [('1962', 'The beginning', 'The Bengaluru Branch of the Institute of Chartered Accountants of India (ICAI) was set up on 1 April 1962, by Notification No. 1-CA (24/61) dated 19 March 1962.'),
             ('Growth', 'The largest branch of ICAI', 'From an initial membership of 110, the branch has grown into a community of over 20,000 members and more than 40,000 Chartered Accountancy students. It works under the Southern India Regional Council (SIRC), Chennai.'),
             ('Learning', 'Raising the bar, continually', 'Through conferences, seminars, workshops, teleconferences and study circle meetings, the branch gives members a place to reflect, discuss and keep up with new areas of practice.'),
             ('Today', 'Best Branch in the country', 'Its focus on knowledge, ethics and professional responsibility has earned the branch recognition as the Best Branch in the country many times.')]
    tl = ''.join(f'<li><span class="tl-tag">{e(a)}</span><h3>{e(b)}</h3><p>{e(c)}</p></li>' for a, b, c in story)
    do = [('Conferences', 'Large gatherings on current professional topics.', 'users'), ('Seminars', 'Focused sessions for members and students.', 'mic'),
          ('Workshops', 'Hands-on learning across new areas of practice.', 'laptop'), ('Teleconferences', 'Learning that reaches members wherever they are.', 'tv'),
          ('Study circle meetings', 'Regular discussion and dialogue among peers.', 'book')]
    cards = ''.join(f'<div class="task"><span class="ic">{ic(icon)}</span><span><b>{e(t)}</b><small>{e(s)}</small></span></div>' for t, s, icon in do)
    p1, p2 = C['raw_about'], None
    body = hero('About the branch', [('About', None)], 'The home of learning for chartered accountants in Bengaluru, and the largest branch of ICAI.',
                kick='Southern India Regional Council, since 1962', ctas=[('Read our story', '#story'), ('What we do', '#do')]) + f'''
<section id="story" aria-labelledby="st-h"><div class="wrap story">
  <div class="story-photos">
    <figure class="ph-a">{figimg({'src': 'img/branch-office-bearers.jpg', 'w': 1000, 'h': 890}, 'Office bearers of the branch outside the branch building')}<figcaption>Office bearers outside the branch building</figcaption></figure>
    <figure class="ph-b">{figimg({'src': 'img/icai-bhawan.jpg', 'w': 760, 'h': 741}, 'ICAI Bhawan, the branch building in Vasanth Nagar')}</figure>
  </div>
  <div><span class="rule" aria-hidden="true"></span><h2 id="st-h">Welcome to ICAI Bengaluru Branch (SIRC)</h2><ol class="timeline">{tl}</ol></div>
</div></section>
<section class="stats solo" aria-label="The branch in numbers"><div class="wrap">
  <div class="stat"><b data-to="1962" data-plain>1962</b><span>Year the branch was set up</span></div>
  <div class="stat"><b data-to="20000" data-suffix="+">20,000+</b><span>Members</span></div>
  <div class="stat"><b data-to="40000" data-suffix="+">40,000+</b><span>CA students</span></div>
  <div class="stat"><b data-to="3">3</b><span>Centres across the city</span></div>
</div></section>
<section class="events-sec" id="do" aria-labelledby="do-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="do-h">Learning for the CA community, all year round</h2><p>The branch runs programmes on topics of current professional interest for chartered accountants and students.</p></div></div>
  <div class="do five">{cards}</div>
</div></section>
<section aria-labelledby="ce-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ce-h">Our centres</h2></div><a class="more" href="contact.html">Contact the branch {ic("right")}</a></div>
  {centres_html()}
</div></section>'''
    page('about.html', f'About the branch | {BRANCH}', 'History of ICAI Bengaluru Branch (SIRC), set up in 1962, and what it does for members and students.', 'about', body)


def committee():
    def card(n, r, grp=''):
        im = ob_photo(n)
        return f'<article class="pcard" data-grp="{grp}"><div class="pcard-ph">{figimg(im, "CA. " + n)}</div><div class="pcard-tx"><span class="role">{e(r)}</span><h3>CA. {e(n)}</h3></div></article>'
    bear = ''.join(card(n, r) for n, r in BEARERS[:4])
    others = [('Vinod Garg', 'Chairman, SICASA', 'sicasa'), ('Shree Raksha', 'Member', 'committee'), ('Chandra Prakash Jain T G T', 'Member', 'committee'), ('Raghavendra Hegde', 'Member', 'committee')]
    oth = ''.join(card(n, r, g) for n, r, g in others)
    body = hero('Managing Committee, 2026-27', [('About', 'about.html'), ('Managing Committee', None)], 'The elected committee that leads the branch, its programmes and its services for the year.',
                kick='Term 2026-27', ctas=[('Meet the team', '#ob'), ("Chairperson's message", 'chairperson.html')]) + f'''
<section id="ob" aria-labelledby="ob-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ob-h">Office bearers</h2><p>The four office bearers run the branch day to day.</p></div></div>
  <div class="pgrid">{bear}</div>
</div></section>
<section class="people-sec" aria-labelledby="mm-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="mm-h">Committee and SICASA</h2><p>Filter the list to find the right person quickly.</p></div>
    <div class="seg chips-f" data-filter="#mm-grid" role="group" aria-label="Filter members"><button type="button" aria-pressed="true" data-f="">All <span class="cnt">4</span></button><button type="button" aria-pressed="false" data-f="sicasa">SICASA <span class="cnt">1</span></button><button type="button" aria-pressed="false" data-f="committee">Committee <span class="cnt">3</span></button></div></div>
  <div class="pgrid" id="mm-grid">{oth}</div>
  <p class="people-note">Names and roles as listed by ICAI on <a href="https://bengaluru.icai.org/ClntAbout/Office_Bearers">bengaluru.icai.org</a>. Contact the branch office to reach a committee member.</p>
</div></section>'''
    page('committee.html', f'Managing Committee | {BRANCH}', 'Office bearers and members of the Managing Committee of ICAI Bengaluru Branch (SIRC) for 2026-27.', 'about', body)


def roll():
    rows = []
    for r in C['roll']:
        per = clean(r['period'])
        star = per.startswith('*')
        per = per.lstrip('*')
        rows.append(f'<tr><td class="per"><span>{e(per)}{"<sup>*</sup>" if star else ""}</span></td><td data-label="Chairman">{e(r["chair"])}</td><td data-label="Secretary">{e(r["sec"]) or "<span class=muted>Not listed</span>"}</td></tr>')
    rows.reverse()
    main = f'''<div class="tool-row"><label class="search">{ic("search")}<span class="sr-only">Search the roll</span><input type="search" placeholder="Search by name or year" data-search="#roll-t tbody tr"></label><span class="muted count" data-count-of="#roll-t tbody tr">{len(rows)} terms</span></div>
<div class="tbl roll"><table id="roll-t"><caption class="sr-only">Chairmen and Secretaries of the branch since 1962</caption><thead><tr><th scope="col">Term</th><th scope="col">Chairman</th><th scope="col">Secretary</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="empty-msg" hidden>No names match your search.</p>
<p class="muted small">Newest first. An asterisk marks terms shown that way in the branch's records.</p>'''
    body = hero('Roll of Honour', [('About', 'about.html'), ('Roll of Honour', None)], 'The Chairmen and Secretaries who have led the branch since 1962.',
                kick='Since 1962', tone='gold') + layout(main, 'about', 'roll-of-honour.html')
    page('roll-of-honour.html', f'Roll of Honour | {BRANCH}', 'Chairmen and Secretaries of ICAI Bengaluru Branch (SIRC) from 1962 to date.', 'about', body)


def chairperson():
    paras = [re.sub(r'\s+([,.;:!])', r'\1', clean(p)) for p in C['chair_letter']]
    sanskrit = next(p for p in paras if 'उद्यमेन' in p)
    roman = next(p for p in paras if p.startswith('Udyamena'))
    body_p = []
    for p in paras:
        if p in (sanskrit, roman) or p.startswith(('Yours', 'CA Kavitha')):
            continue
        if p.startswith('It means that'):
            body_p.append(f'<figure class="shloka"><blockquote lang="sa">{e(sanskrit.strip(chr(8220) + chr(8221) + chr(34)))}</blockquote><figcaption><i>{e(roman)}</i></figcaption></figure>')
        body_p.append(f'<p>{e(p)}</p>')
    letter = ''.join(body_p)
    main = f'''<article class="letter">
  <header class="letter-head">{figimg({'src': 'img/people/297135df-b6f1-4dc0-bf49-5d9c88db4d77.jpg', 'w': 720, 'h': 840}, 'CA. Kavitha Paramesh', 'lh-ph', lazy=False)}<div><span class="role">Chairperson, 2026-27</span><h2>CA. Kavitha Paramesh</h2><p class="muted">Chairperson's communique, November 2026 newsletter</p></div></header>
  <div class="prose letter-body">{letter}</div>
  <p class="sign">Yours,<br><b>CA. Kavitha Paramesh</b><br>Chairperson, 2026-27</p>
</article>'''
    body = hero("Chairperson's communique", [('About', 'about.html'), ("Chairperson's desk", None)], 'A message to members from CA. Kavitha Paramesh on effort, lifelong learning and the road ahead for the branch.',
                kick='Driven by udyama', ctas=[('Read the letter', '#letter'), ('Meet the committee', 'committee.html')], tone='rose') + layout(f'<div id="letter">{main}</div>', 'about', 'chairperson.html')
    page('chairperson.html', f"Chairperson's desk | {BRANCH}", "The Chairperson's communique to members of ICAI Bengaluru Branch (SIRC).", 'about', body)


def media():
    papers = sorted({m['paper'] for m in C['media']})
    chips = '<button type="button" aria-pressed="true" data-f="">All</button>' + ''.join(f'<button type="button" aria-pressed="false" data-f="{e(p)}">{e(p)}</button>' for p in papers)
    cards = ''.join(f'<a class="clip" href="{m["img"]["src"]}" data-lb data-cap="{e(m["paper"])}, {e(m["date"].replace("-", " "))}" data-grp="{e(m["paper"])}">{figimg(m["img"], m["paper"] + " clipping, " + m["date"].replace("-", " "))}<span class="clip-tx"><b>{e(m["paper"])}</b><small>{e(m["date"].replace("-", " "))}</small></span></a>' for m in C['media'])
    body = hero('Media corner', [('About', 'about.html'), ('Media corner', None)], 'The branch in the press: newspaper clippings from Deccan Herald, Times of India and more.',
                kick='In the news', tone='teal') + f'''
<section aria-label="Clippings"><div class="wrap">
  <div class="tool-row"><div class="seg chips-f" data-filter="#clips" role="group" aria-label="Filter by newspaper">{chips}</div><span class="muted count">{len(C["media"])} clippings</span></div>
  <div class="clips" id="clips">{cards}</div>
</div></section>'''
    page('media.html', f'Media corner | {BRANCH}', 'Newspaper coverage of ICAI Bengaluru Branch (SIRC).', 'about', body)


def gallery():
    items = ''.join(f'<a class="gi" href="{g["img"]["src"]}" data-lb data-cap="{e(clean(g["caption"]))}" data-text="{e(clean(g["caption"]).lower())}">{figimg(g["img"], clean(g["caption"]))}<span>{e(clean(g["caption"]))}</span></a>' for g in C['gallery'])
    body = hero('Branch gallery', [('About', 'about.html'), ('Gallery', None)], 'Seminars, conferences, celebrations and milestones: the branch in pictures.',
                kick='Photo albums', tone='violet') + f'''
<section aria-label="Photos"><div class="wrap">
  <div class="tool-row"><label class="search">{ic("search")}<span class="sr-only">Search albums</span><input type="search" placeholder="Search by event or name" data-search="#gal .gi"></label><span class="muted count" data-count-of="#gal .gi">{len(C["gallery"])} photos</span></div>
  <div class="gal" id="gal">{items}</div>
  <p class="empty-msg" hidden>No photos match your search.</p>
</div></section>'''
    page('gallery.html', f'Gallery | {BRANCH}', 'Photos from programmes and events of ICAI Bengaluru Branch (SIRC).', 'about', body)


# ---------- Members ----------
def events_page(kind):
    is_m = kind == 'members'
    main = f'''<div class="sec-head flat"><div><h2>{"Seminars, study circles and CPE" if is_m else "SICASA and student programmes"}</h2><p>Open events, grouped by month. Fees, CPE hours and seats are on each event page.</p></div></div>
<div class="ev-months" data-events-page="{kind}"></div>
{ctas(("Open the event portal", PORTAL), ("Contact the branch", "branch-contacts.html"))}'''
    if is_m:
        body = hero('Members events', [('Members', None), ('Events', None)], 'Seminars, study circles and CPE programmes for members of the branch.',
                    kick='Member programmes', ctas=[('Register for an event', PORTAL), ('Know your CPE hours', 'https://cpe.icai.org/')], tone='rose') + layout(main, 'members', 'member-events.html')
        page('member-events.html', f'Members events | {BRANCH}', 'Upcoming seminars, study circles and CPE programmes for members.', 'members', body)
    else:
        body = hero('Students events', [('Students', None), ('Events', None)], 'Events for CA students run by the branch and SICASA.',
                    kick='Calendar of events', ctas=[('Open the event portal', PORTAL)], tone='teal') + layout(main, 'sicasa', 'student-events.html')
        page('student-events.html', f'Students events | {BRANCH}', 'Upcoming SICASA and student events of ICAI Bengaluru Branch (SIRC).', 'students', body)


def mdp():
    t = C['raw_mdp']
    body_t = cut(t, 'Hence in numerable', 'For further details')
    body_t = body_t.replace('Hence in numerable programmes are being organized', 'Many programmes are organised')
    main = md(body_t) + note('For details of the Management Development Programmes, call <a href="tel:+918030563512">080 3056 3512</a> / 500 or email <a href="mailto:bangalore@icai.org">bangalore@icai.org</a> or <a href="mailto:blrprogrammes@icai.org">blrprogrammes@icai.org</a>.')
    body = hero('Management Development Programmes', [('Members', None), ('MDP', None)], 'Open and in-house programmes for finance and non-finance executives of corporates, PSUs and government organisations.',
                kick='MDP', ctas=[('Contact MDP', 'mailto:blrprogrammes@icai.org'), ('Finance for Non-Finance Executives', 'fnfe.html')], tone='rose') + layout(f'<div class="prose wide">{main}</div>', 'members', 'mdp.html')
    page('mdp.html', f'Management Development Programmes | {BRANCH}', 'Management Development Programmes run by ICAI Bengaluru Branch (SIRC).', 'members', body)


def fnfe():
    main = f'''<div class="prose wide"><span class="tag">XXIIIrd batch, weekends</span><h2>Course on Finance for Non-Finance Executives (FNFE)</h2><p>A Management Development Programme for professionals who are not from a finance background.</p></div>
{facts([("Dates", "9 November 2024 to 21 December 2024"), ("Venue", "S. Narayanan Auditorium, ICAI Bhawan, Vasanth Nagar"), ("Time", "10 am to 6:30 pm"), ("Day", "Saturdays, full day"), ("Weeks", "7 weekend Saturdays"), ("Breaks", "15 minute tea, lunch 2 to 2:30 pm")])}
{note("The listing above is for the 23rd batch, as published by the branch. Call <a href='tel:+918043944868'>080 4394 4868</a> / 876 or email <a href='mailto:blrprogrammes@icai.org'>blrprogrammes@icai.org</a> to ask about the next batch.")}
{ctas(("Course details", "https://docs.google.com/document/d/1w0vzB5ICPnlthPQyLape6QzyEcIdSoMA/edit?usp=sharing&ouid=113432898068311765676&rtpof=true&sd=true"), ("Register", "https://bangaloreicai.org/home/event_details?id=18958"))}'''
    body = hero('Finance for Non-Finance Executives', [('Members', None), ('FNFE', None)], 'A weekend course on accounts and finance for engineers, doctors, HR staff, administrators and entrepreneurs.',
                kick='A Management Development Programme', tone='rose') + layout(main, 'members', 'fnfe.html')
    page('fnfe.html', f'Finance for Non-Finance Executives | {BRANCH}', 'The FNFE weekend course from ICAI Bengaluru Branch (SIRC).', 'members', body)


def member_courses():
    def lst(xs):
        return '<ul class="course-list">' + ''.join(f'<li><a href="{e(h)}">{ic("award")}<span>{e(clean(t))}</span>{ic("right", "chev")}</a></li>' for t, h in xs) + '</ul>'
    main = f'''<h2 class="h-sec">Certificate courses for members</h2>{lst(C["courses_cert"])}
<h2 class="h-sec">Post qualification courses</h2>{lst(C["courses_pq"])}
{note("Courses are run by ICAI. Each link opens the course list on icai.org, with fees, eligibility and how to enrol.")}'''
    body = hero('Member courses', [('Members', None), ('Member courses', None)], 'Certificate courses for members and post qualification courses offered by ICAI.',
                kick='Courses offered by ICAI', tone='rose') + layout(main, 'members', 'member-courses.html')
    page('member-courses.html', f'Member courses | {BRANCH}', 'ICAI certificate and post qualification courses for members.', 'members', body)


POLICY_HELP = '<p class="muted small">ICAI Bhawan, 16/O Millers Tank Bed Area, Vasanth Nagar, behind Mahaveer Jain Hospital, Bengaluru 560052. Phone <a href="tel:+918043944868">080 4394 4868</a> / 876. Email <a href="mailto:blritt@icai.org">blritt@icai.org</a>.</p>'


def policy(fname, raw_key, title, intro, start, end, current):
    t = C[raw_key]
    body_t = cut(t, start, end)
    main = f'<div class="prose wide policy">{md(body_t)}</div>{POLICY_HELP}'
    body = hero(title, [('Members', None), (title, None)], intro, kick='Online payments and registration', tone='indigo') + layout(main, 'members', current)
    page(fname, f'{title} | {BRANCH}', intro, 'members', body)


def policies():
    policy('payment-terms.html', 'raw_epayments', 'E-payment terms and conditions', 'Please read these terms carefully before you pay online.', '## Read these terms carefully', 'Also read our', 'payment-terms.html')
    policy('privacy-policy.html', 'raw_privacy_policy', 'Privacy policy', 'We respect the privacy of those who visit our website.', '## Our privacy policy', 'Also read our', 'privacy-policy.html')
    policy('cancellation-policy.html', 'raw_cancellation_policy', 'Cancellation policy', 'Please read this policy before you register.', '## Cancellation policy', 'Also read our', 'cancellation-policy.html')
    policy('refund-policy.html', 'raw_refund_policy', 'Refund policy', 'Please read this policy before you register.', '## Refund policy', 'Also read our', 'refund-policy.html')


# ---------- Students ----------
def sicasa():
    t = C['sicasa_raw']
    intro = cut(t, '## Southern India Chartered Accountants Students Association', '=== section section sc-act')
    acts = re.findall(r'^- (.+)$', cut(t, '=== section section sc-act', '=== section section sc-com'), re.M)
    team = ''.join(f'<article class="scard">{figimg(m["img"], m["name"])}<div><span class="role">{e(m["role"])}</span><h3>{e(m["name"])}</h3></div></article>' for m in C['sicasa_team'])
    act = ''.join(f'<li>{ic("cap")}{e(a)}</li>' for a in acts)
    body = hero('About SICASA', [('Students', None), ('SICASA', None)], 'The students wing of the Southern India Regional Council of ICAI, run from the Bengaluru Branch.',
                kick='SICASA 2026-27', ctas=[('Meet the team', '#team'), ('Students events', 'student-events.html')], tone='teal') + f'''
<section aria-labelledby="sc-h"><div class="wrap split">
  <div class="prose">{md(intro).replace("<h2>", '<h2 id="sc-h">', 1)}</div>
  <div class="card act-card"><h3>What the Bengaluru Branch of SICASA organises</h3><ul class="act-list">{act}</ul></div>
</div></section>
<section class="people-sec" id="team" aria-labelledby="tm-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="tm-h">SICASA Managing Committee 2026-27</h2><p>{len(C["sicasa_team"])} students leading SICASA this year.</p></div><a class="more" href="sicasa-message.html">Chairman's message {ic("right")}</a></div>
  <div class="sgrid">{team}</div>
</div></section>'''
    page('sicasa.html', f'About SICASA | {BRANCH}', 'SICASA, the students wing of SIRC of ICAI, at the Bengaluru Branch.', 'students', body)


def sicasa_message():
    main = f'''<article class="letter"><header class="letter-head">{figimg({'src': 'img/people/dcfa55ed-7f64-4107-9e3e-34f41bac75af.jpg', 'w': 720, 'h': 800}, 'CA. Vinod Garg', 'lh-ph', lazy=False)}<div><span class="role">Chairman, SICASA</span><h2>CA. Vinod Garg</h2><p class="muted">Bengaluru Branch of SICASA, 2026-27</p></div></header>
{note("The Chairman's message for 2026-27 has not been published yet. Meanwhile, see the latest SICASA newsletter and upcoming student events.")}
{ctas(("SICASA newsletters", "sicasa-newsletters.html"), ("Students events", "student-events.html"))}</article>'''
    body = hero("SICASA Chairman's message", [('Students', None), ('SICASA', 'sicasa.html'), ("Chairman's message", None)], 'A message to students from CA. Vinod Garg, Chairman, SICASA.',
                kick='Driven by learning', tone='teal') + layout(main, 'sicasa', 'sicasa-message.html')
    page('sicasa-message.html', f"SICASA Chairman's message | {BRANCH}", "Message from the Chairman of SICASA, Bengaluru Branch.", 'students', body)


def course_page(fname, group, title, crumbs, intro, kick, main, tone='green', active='students', ctas_=()):
    body = hero(title, crumbs, intro, kick=kick, ctas=ctas_, tone=tone) + layout(main, group, fname)
    page(fname, f'{title} | {BRANCH}', intro, active, body)


ITT_TEXT = [l for l in (ROOT / 'tools' / 'itt_course.txt').read_text().split('\n') if l.strip()]
REG = 'https://www.icaionlineregistration.org/Admin_Module/Login.aspx'


def itt_pages():
    links = ''.join(f'<a class="task" href="{h}"><span class="ic">{ic(i)}</span><span><b>{t}</b><small>{s}</small></span></a>' for t, s, h, i in [
        ('Registration', 'Batches, fee and documents to send', 'itt-registration.html', 'cal'), ('Results', 'Search by name or registration number', 'itt-results.html', 'trend'),
        ('Certificate', 'Download it from the Cloud Campus portal', 'itt-certificate.html', 'award'), ('Module test and exam', 'Schedule, rules and study material', 'itt-module-test.html', 'file')])
    main = f'''<div class="prose wide"><h2>CA Student 100 hours ICITSS, Information Technology Training</h2><p>{e(ITT_TEXT[0])}</p></div>
{facts([("Daily classes", "6 hours, minimum"), ("Duration", "15 working days"), ("Attendance", "90%, minimum"), ("Fee", "Rs. 6,500 per student")])}
<div class="prose wide"><h3>Highlights of the course</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in ITT_TEXT[1:5])}</ul></div>
<h2 class="h-sec">Everything about ITT</h2><div class="do two">{links}</div>
<h2 class="h-sec">ITT centres</h2>{centres_html()}'''
    course_page('itt.html', 'itt', 'Information Technology Training (ITT)', [('Students', None), ('ITT', None)], 'The 100 hour ICITSS course on information technology for CA students.',
                'ICITSS', main, ctas_=[('Register on the portal', REG), ('Module test and exam', 'itt-module-test.html')])

    t = C['raw_registration']
    main = f'''<div class="prose wide">{md(cut(t, "## ICITSS", "Important notice"))}</div>
{note("<b>Important notice.</b> No new batches are released on 8 March. Registration is through the Cloud Campus portal only.", "warn")}
{facts([("Centres", "Vasanth Nagar (Branch) and Basavanagudi (South Centre)"), ("Fee", "Rs. 6,500"), ("Seats", "First come, first served. Classes run depending on batch strength"), ("Advanced IT", "AICITSS classes are physical classes in Bengaluru")])}
<div class="prose wide" id="docs">{md(cut(t, "### Documents to submit", "[Click here"))}</div>
{ctas(("Register on the Cloud Campus portal", REG), ("About the ITT course", "itt.html"))}'''
    course_page('itt-registration.html', 'itt', 'ITT registration', [('Students', None), ('ITT', 'itt.html'), ('Registration', None)], 'Register for ICITSS (ITT) through the Cloud Campus portal.',
                'Registration is open', main, ctas_=[('Register on the portal', REG), ('Documents needed', '#docs')])

    rs = C['results']
    marks = [r['marks'] for r in rs]
    rows = ''.join(f'<tr data-n="{r["n"]}" data-m="{r["marks"]}" data-name="{e(r["name"].lower())}"><td>{r["n"]}</td><td class="reg">{e(r["reg"])}</td><td>{e(r["name"])}<small class="reg-sm">{e(r["reg"])}</small></td><td class="num"><span class="mk{" ok" if r["marks"] >= 35 else ""}">{r["marks"]}</span></td></tr>' for r in rs)
    main = f'''<div class="sec-head flat"><div><span class="tag">Module 2 held on 11 October 2022</span><h2>Batch 1061, Re-Module 2</h2></div></div>
<ul class="kstats"><li><b>{len(rs)}</b><span>Students</span></li><li><b>{max(marks)}</b><span>Highest score</span></li><li><b>{sum(marks) / len(marks):.1f}</b><span>Average score</span></li><li><b>{sum(1 for m in marks if m >= 35)}</b><span>Scored 35 or more</span></li></ul>
<div class="tool-row"><label class="search">{ic("search")}<span class="sr-only">Search results</span><input type="search" placeholder="Search by name or registration number" data-search="#res-t tbody tr"></label>
<div class="seg" role="group" aria-label="Sort" data-sort="#res-t"><button type="button" aria-pressed="true" data-k="n">Original</button><button type="button" aria-pressed="false" data-k="m">Top score</button><button type="button" aria-pressed="false" data-k="name">A to Z</button></div></div>
<div class="tbl"><table id="res-t"><caption class="sr-only">ITT Re-Module 2 results, batch 1061</caption><thead><tr><th scope="col">#</th><th scope="col" class="reg">Registration no.</th><th scope="col">Student name</th><th scope="col" class="num">Module 2 marks</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="empty-msg" hidden>No student matches your search.</p>'''
    course_page('itt-results.html', 'itt', 'ITT results', [('Students', None), ('ITT', 'itt.html'), ('Results', None)], 'Search your ITT module result by name or registration number.',
                'Batch 1061, Re-Module 2', main, ctas_=[('ITT certificate', 'itt-certificate.html')])

    def cert(fname, group, label, crumb_parent, back):
        main = f'''{note("Your certificate is available online on the <a href='https://www.icaionlineregistration.org/'>icaionlineregistration.org</a> Cloud Campus portal.")}
<h2 class="h-sec">What to do</h2><ol class="steps"><li><b>Log in to the Cloud Campus portal</b><span>Use the button below to open the portal's login page.</span></li><li><b>Fill in the feedback</b><span>Fill in the feedback on the Cloud Campus portal. Your certificate is then available on the same portal.</span></li></ol>
{ctas(("Log in and fill in the feedback", REG), back)}'''
        course_page(fname, group, f'{label} certificate', [('Students', None), crumb_parent, ('Certificate', None)], 'Your certificate is available online on the Cloud Campus portal.',
                    f'{"ICITSS" if group == "itt" else "AICITSS"}, available online', main, ctas_=[('Log in to the portal', REG)])
    cert('itt-certificate.html', 'itt', 'ITT', ('ITT', 'itt.html'), ('ITT results', 'itt-results.html'))

    t = C['raw_module-test']
    subj = re.findall(r'- \[(.+?)PDF\]\(([^)]+)\)', t)
    subj_html = '<ul class="course-list">' + ''.join(f'<li><a href="{e(h)}">{ic("file")}<span>{e(n)}</span><small class="pdf">PDF</small></a></li>' for n, h in subj) + '</ul>'
    main = f'''{note("<b>Exam dates are updated on this page.</b> The next ITT exam is on 27 April at the Vasanth Nagar branch, 11 am to 12 pm.", "warn")}
<h2 class="h-sec">Exam schedule</h2><div class="tbl"><table><thead><tr><th scope="col">Date</th><th scope="col">Batch</th><th scope="col">Module 2</th><th scope="col">Online exam</th><th scope="col">Marks</th></tr></thead><tbody><tr><td colspan="5" class="muted">The exam schedule will be updated here.</td></tr></tbody></table></div>
<div class="two-col"><div class="card"><h3>Instructions</h3><ul class="dots"><li>Formal dress is required for tests and exams.</li><li>ID cards are mandatory. You will not be allowed into the exam hall without one.</li><li>Arrive at the premises on time, not earlier.</li></ul></div>
<div class="card"><h3>Passing criteria</h3><ul class="kfacts mini"><li><span>Each module test and the online exam</span><b>50%</b></li><li><span>Aggregate to pass ITT</span><b>60%</b></li></ul></div></div>
<div class="card venue">{ic("pin")}<div><h3>Venue for the online exam</h3><p>Basavanagudi Branch (South Centre), Sanjay Towers, 216 Subbarama Chetty Road, Bengaluru 560004. Phone <a href="tel:+918026621434">080 2662 1434</a>.</p></div></div>
<h2 class="h-sec" id="subjects">Subjects of ICITSS ITT (PDF files)</h2>{subj_html}'''
    course_page('itt-module-test.html', 'itt', 'Module test and online exam', [('Students', None), ('ITT', 'itt.html'), ('Module test', None)], 'Exam dates, instructions and study material for ITT.',
                'ICITSS, ITT exams', main, ctas_=[('Study material', '#subjects')])

    # Advanced ITT
    t = C['raw_advanced_itt']
    para = cut(t, 'The Course develop', '\n')
    hl = re.findall(r'^- (.+)$', cut(t, '### The highlights', 'Note:'), re.M)
    nt = cut(t, 'Note:', '=== section ai-br').strip()
    main = f'''<div class="prose wide"><h2>CA Student 100 hours Advanced ITT</h2><p>{e(clean(para.replace("The Course develop", "The course develops")))}</p></div>
{facts([("Daily classes", "6 hours, minimum"), ("Duration", "15 working days"), ("Attendance", "90%, minimum"), ("Fee", "Rs. 7,500 per student")])}
<div class="prose wide"><h3>Highlights of the course</h3><ul>{"".join(f"<li>{inline(x)}</li>" for x in hl)}</ul></div>
{note(inline(nt))}
<h2 class="h-sec">Advanced ITT centre</h2><div class="card venue">{ic("pin")}<div><h3>Race Course Road Centre</h3><p>29/1 Race Course Road, Gandhi Nagar, Bengaluru 560002, next to SBI. Phone <a href="tel:+918040929607">080 4092 9607</a>.</p></div></div>
<div class="map-frame big"><iframe src="{e(MAP_RC)}" title="Map of the Race Course Road Centre" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>'''
    course_page('advanced-itt.html', 'ait', 'Advanced Information Technology Training', [('Students', None), ('Advanced ITT', None)], 'The course on Advanced Information Technology (AICITSS) for CA students.',
                'AICITSS', main, ctas_=[('Registration', 'ait-registration.html'), ('Certificate', 'ait-certificate.html')])

    t = C['raw_ait_registration']
    main = f'''<div class="prose wide">{md(cut(t, "## AICITSS", "Important notice"))}</div>
{note("<b>Important notice.</b> No new batches are released on 8 March 2025. Registration is through the Cloud Campus portal only.", "warn")}
{facts([("Fee", "Rs. 7,500"), ("Seats", "First come, first served. Classes run depending on batch strength"), ("Mode", "Physical classes in Bengaluru"), ("Registration", "Cloud Campus portal only")])}
{ctas(("Register on the Cloud Campus portal", REG), ("About the course", "advanced-itt.html"))}
<h2 class="h-sec">Find us</h2><div class="map-frame big"><iframe src="{e(iframes(t)[0])}" title="Map of ICAI Bhawan" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>'''
    course_page('ait-registration.html', 'ait', 'Advanced ITT registration', [('Students', None), ('Advanced ITT', 'advanced-itt.html'), ('Registration', None)], 'Register for AICITSS (Advanced ITT) through the Cloud Campus portal.',
                'Registration is open', main, ctas_=[('Register on the portal', REG)])

    main = f'''<div class="prose wide"><h2>Advanced ITT exam</h2><p>Final students are tested on the Advanced Integrated Course on Information Technology and Soft Skills (AICITSS) through an online test paper or an OMR test paper. The test is conducted by the Examination Department.</p></div>
{note("<b>To be eligible for the Final Examination</b>, you must qualify in this test with the required grades. The grades appear in the mark sheet of the Final Examination.", "warn")}
{facts([("Who is tested", "Final students"), ("Subject", "AICITSS"), ("Format", "Online or OMR test paper"), ("Conducted by", "Examination Department"), ("Grades", "Shown in the Final Examination mark sheet")])}
{ctas(("Go to the exam portal", "https://advit.icaiexam.icai.org/"), ("About the course", "advanced-itt.html"))}'''
    course_page('ait-retest.html', 'ait', 'Advanced ITT exam re-test', [('Students', None), ('Advanced ITT', 'advanced-itt.html'), ('Re-test', None)], 'The AICITSS test is conducted by the ICAI Examination Department.',
                'AICITSS exam', main, ctas_=[('Go to the exam portal', 'https://advit.icaiexam.icai.org/')])
    cert('ait-certificate.html', 'ait', 'Advanced ITT', ('Advanced ITT', 'advanced-itt.html'), ('About the course', 'advanced-itt.html'))


def oc_gmcs():
    t = C['raw_orientation_course']
    body_t = cut(t, '## Objectives', '## Register')
    main = f'''{facts([("Duration", "15 days"), ("Total hours", "90 hours"), ("Batch size", "50 students"), ("Fee", "Rs. 7,000 per student")])}
<div class="prose wide" id="details">{md(body_t)}</div>
<div class="card venue">{ic("pin")}<div><h3>Register</h3><p>Registration is through the Cloud Campus portal only. ICAI Bhawan, 16/O Millers Tank Bed Area, Vasanth Nagar, Bengaluru 560052.</p></div></div>
{ctas(("Register on the Cloud Campus portal", REG), ("Course details (PDF)", "http://bangaloreicai.org/downloads/ipcc.pdf"))}'''
    course_page('orientation.html', 'courses', 'ICITSS Orientation Course', [('Students', None), ('Orientation Course', None)], 'A 15 day full time course to groom you as a CA professional.',
                'ICITSS, IPCC orientation', main, ctas_=[('Register on the portal', REG), ('Course details', '#details')])

    t = C['raw_gmcs']
    body_t = cut(t, '## Objectives', 'Fees\n')
    forms = re.findall(r'- \[(.+?)\]\(([^)]+)\)', cut(t, 'Application forms'))
    main = f'''{facts([("Duration", "15 days, full time"), ("Total hours", "90 hours"), ("Batch size", "50 students"), ("Fee", "Rs. 7,000 per student")])}
<div class="prose wide" id="learn">{md(body_t)}</div>
<h2 class="h-sec">Application forms</h2><ul class="course-list">{"".join(f'<li><a href="{e(h)}">{ic("file")}<span>{e(clean(n))}</span><small class="pdf">PDF</small></a></li>' for n, h in forms)}</ul>
{ctas(("Register on the Cloud Campus portal", REG))}'''
    course_page('gmcs.html', 'courses', 'General Management and Communication Skills', [('Students', None), ('GMCS', None)], 'A 15 day full time course for CA students in the last 12 months of practical training.',
                'GMCS I and GMCS II', main, ctas_=[('Register on the portal', REG), ('What you will learn', '#learn')])


# ---------- Library ----------
ACRONYMS = {'GST', 'SICASA', 'ICAI', 'AI', 'SA', 'ISA', 'FEMA', 'ICDS', 'IND', 'AS', 'TDS', 'CA'}


def tidy_caps(t):
    t = t.replace('ACCUNTANCY', 'ACCOUNTANCY')
    if t != t.upper() or len(t) < 4:
        return t
    return ' '.join(w if w in ACRONYMS else (w.lower() if w.lower() in ('and', 'in', 'of', 'on', 'the') else w.title()) for w in t.split())


MONTHS = 'January February March April May June July August September October November December'.split()


def lib_title(kind, t):
    t = clean(t)
    if kind in ('branch', 'sicasa'):
        m = re.search(r'(' + '|'.join(MONTHS) + r')\s*-?\s*(\d{4})', t, re.I)
        return f'{m.group(1).title()} {m.group(2)}' if m else t
    if kind in ('annual', 'activity'):
        m = re.search(r'(19|20)\d\d', t)
        return m.group(0) if m else t
    return tidy_caps(t)


def lib_page(fname, kind, items, title, intro, kick, label):
    cards = []
    for it in items:
        name = lib_title(kind, it['title'])
        url = it['url'] or 'https://bangaloreicai.org/home/newsLetters?category=0'
        if kind == 'background':
            m = re.match(r'(\d{1,2})\.(\d{1,2})\.(\d{4})\s*-\s*(.*)', name)
            date = f'{int(m.group(1))} {MONTHS[int(m.group(2)) - 1][:3]} {m.group(3)}' if m else ''
            name = tidy_caps(re.sub(r'\s*Background Material$', '', m.group(4) if m else name))
            cards.append(f'<a class="doc" href="{e(url)}"><span class="doc-ic">{ic("file")}</span><span><b>{e(name)}</b><small>{e(date or "Background material")}</small></span>{ic("right", "chev")}</a>')
            continue
        im = it['img']
        cover = figimg(im, f'{label} {name}') if im and im['w'] >= 200 else f'<span class="cover-ph"><b>{e(name)}</b><small>{e(label)}</small></span>'
        kind_lbl = 'Download PDF' if url.lower().endswith('.pdf') else 'Open'
        cards.append(f'<a class="book" href="{e(url)}"><span class="book-cv">{cover}</span><span class="book-tx"><small>{e(label)}</small><b>{e(name)}</b><span class="dl">{kind_lbl} {ic("right")}</span></span></a>')
    grid = f'<div class="docs">{"".join(cards)}</div>' if kind == 'background' else f'<div class="books">{"".join(cards)}</div>'
    main = f'''<div class="tool-row"><label class="search">{ic("search")}<span class="sr-only">Search</span><input type="search" placeholder="Search by keyword" data-search="#lib > *"></label><span class="muted count">{len(items)} items</span></div>
<div id="lib">{grid}</div><p class="empty-msg" hidden>Nothing matches your search.</p>
{note("Showing the latest items. Older issues are on the <a href='https://bangaloreicai.org/home/newsLetters?category=0'>branch library</a>.")}'''
    crumbs = [('Students', None), ('SICASA', 'sicasa.html'), (title, None)] if kind == 'sicasa' else [('Resources', None), (title, None)]
    body = hero(title, crumbs, intro, kick=kick, tone='violet') + layout(main, 'library' if kind != 'sicasa' else 'sicasa', fname)
    page(fname, f'{title} | {BRANCH}', intro, 'resources' if kind != 'sicasa' else 'students', body)


def library():
    lib_page('newsletters.html', 'branch', C['branch_newsletters'], 'Branch newsletters', 'Read and download the monthly newsletters of the branch.', 'Periodicals', 'Newsletter')
    lib_page('sicasa-newsletters.html', 'sicasa', C['sicasa_newsletters'], 'SICASA newsletters', 'Read and download the SICASA newsletters of the Bengaluru Branch.', 'Periodicals', 'SICASA newsletter')
    lib_page('background-materials.html', 'background', C['background'], 'Background materials', 'Notes and presentations from branch seminars and programmes.', 'Reference materials', 'Background material')
    lib_page('annual-reports.html', 'annual', C['annual'], 'Annual reports', 'Annual reports and financial statements of the branch.', 'Reports', 'Annual report')
    lib_page('activity-reports.html', 'activity', C['activity'], 'Activity reports', 'Yearly activity reports of the branch.', 'Reports', 'Activity report')


def tube():
    cards = ''.join(f'<a class="album" href="{e(a["url"])}"><span class="album-cv">{figimg(a["img"], a["title"])}<span class="play">{ic("yt")}</span></span><span class="album-tx"><b>{e(tidy_caps(clean(a["title"])))}</b><small>{a["count"]:,} videos</small></span></a>' for a in C['tube'])
    main = f'''<div class="sec-head flat"><div><h2>Video albums</h2><p>Workshops, seminars and study circle meetings, recorded by the branch.</p></div></div>
<div class="albums" id="albums">{cards}</div>{ctas(("Open the YouTube channel", "https://www.youtube.com/channel/UC3P24xZySPcyEz3YJmw3qQQ"), ("Live TV", "live-tv.html"))}'''
    body = hero('ICAI Tube', [('Resources', None), ('ICAI Tube', None)], 'Watch the workshops, seminars and study circle meetings of the branch, organised in albums.',
                kick='Video library', ctas=[('Browse albums', '#albums'), ('YouTube channel', 'https://www.youtube.com/channel/UC3P24xZySPcyEz3YJmw3qQQ')], tone='rose') + layout(main, 'library', 'icai-tube.html')
    page('icai-tube.html', f'ICAI Tube | {BRANCH}', 'Video albums of seminars and study circle meetings of ICAI Bengaluru Branch (SIRC).', 'resources', body)


def mailform(fid, to, subject, fields, button):
    inp = []
    for name, label, typ in fields:
        ctl = f'<textarea id="{fid}-{name}" name="{name}" rows="5" required></textarea>' if typ == 'textarea' else f'<input id="{fid}-{name}" name="{name}" type="{typ}" required autocomplete="{ {"email": "email", "tel": "tel", "text": "name" if name == "name" else "off"}[typ] }">'
        inp.append(f'<div class="fld{" full" if typ == "textarea" else ""}"><label for="{fid}-{name}">{label}</label>{ctl}</div>')
    return f'''<form class="mform" data-mailto="{to}" data-subject="{e(subject)}" novalidate>{"".join(inp)}
<div class="full form-foot"><button class="btn btn-primary" type="submit">{button}</button><p class="form-msg" role="status"></p></div></form>'''


def live_tv():
    main = f'''<div class="live-card"><span class="live-dot" aria-hidden="true"></span><div><b>No live event right now</b><p>Live sessions of branch programmes appear here when they start.</p></div><a class="btn btn-ghost btn-sm" href="icai-tube.html">Watch past videos</a></div>
<h2 class="h-sec">Post your questions</h2><p class="muted">Ask the speaker a question about the live session. All fields are required. Sending opens your email app with the question filled in.</p>
{mailform("lt", "info@bangaloreicai.org", "Question for Live TV", [("name", "Name", "text"), ("mobile", "Mobile", "tel"), ("email", "Email", "email"), ("question", "Question", "textarea")], "Send question")}
<p class="muted small">You can also send queries to <a href="mailto:info@bangaloreicai.org">info@bangaloreicai.org</a>.</p>
<div class="card"><h3>Disclaimer</h3><p class="muted small">{inline(cut(C["raw_live_tv"], "### Disclaimer").replace("### Disclaimer", "").strip())}</p></div>'''
    body = hero('Live TV', [('Resources', None), ('Live TV', None)], 'Watch branch programmes live and send your questions to the speakers.', kick='Offline right now', tone='rose') + layout(main, 'library', 'live-tv.html')
    page('live-tv.html', f'Live TV | {BRANCH}', 'Live broadcasts of programmes of ICAI Bengaluru Branch (SIRC).', 'resources', body)


# ---------- Contact ----------
def contact():
    tabs = [('vn', 'Vasanth Nagar (Branch)', MAP_VN), ('bg', 'Basavanagudi (South Centre)', MAP_BG), ('rc', 'Race Course Road Centre', MAP_RC)]
    tb = ''.join(f'<button role="tab" id="mt-{k}" aria-controls="mp-{k}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{e(n)}</button>' for i, (k, n, _) in enumerate(tabs))
    pn = ''.join(f'<div role="tabpanel" id="mp-{k}" aria-labelledby="mt-{k}" class="map-frame big"{"" if i == 0 else " hidden"}><iframe {"src" if i == 0 else "data-src"}="{e(u)}" title="Map of {e(n)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>' for i, (k, n, u) in enumerate(tabs))
    body = hero('Contact the branch', [('Contact', None)], 'Write to us, call us, or visit ICAI Bhawan at Vasanth Nagar.', kick=BRANCH,
                ctas=[('Call 080 4394 4868', 'tel:+918043944868'), ('Leave a message', '#msg')], tone='indigo') + f'''
<section aria-labelledby="c-h"><div class="wrap contact-grid">
  <div class="card">
    <h2 id="c-h" class="h3">Contact details</h2>
    <ul class="cinfo">
      <li>{ic("pin")}<span><b>ICAI Bhawan</b>16/O Millers Tank Bed Area, Vasanth Nagar, behind Mahaveer Jain Hospital, Bengaluru 560052</span></li>
      <li>{ic("phone")}<span><b>Phone</b><a href="tel:+918043944868">080 4394 4868</a> / 876</span></li>
      <li>{ic("mail")}<span><b>Email</b><a href="mailto:bengaluru@icai.org">bengaluru@icai.org</a></span></li>
      <li>{ic("users")}<span><b>Departments</b><a href="branch-contacts.html">Phone numbers and emails, department by department</a></span></li>
    </ul>
  </div>
  <div class="card" id="msg">
    <h2 class="h3">Leave a message</h2>
    <p class="muted small">Sending opens your email app with your message filled in.</p>
    {mailform("ct", "bengaluru@icai.org", "Message from the website", [("name", "Name", "text"), ("mobile", "Mobile", "tel"), ("email", "Email", "email"), ("subject", "Subject", "text"), ("message", "Message", "textarea")], "Send message")}
  </div>
</div></section>
<section class="events-sec" aria-labelledby="map-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="map-h">Find us</h2></div><div class="seg map-tabs" role="tablist" aria-label="Centres" data-tabs>{tb}</div></div>
  {pn}
</div></section>
<section aria-labelledby="ce-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ce-h">Our centres</h2></div></div>
  {centres_html()}
</div></section>'''
    page('contact.html', f'Contact | {BRANCH}', 'Address, phone, email, map and centres of ICAI Bengaluru Branch (SIRC).', 'contact', body)


def branch_contacts():
    t = C['branch_contact_raw']
    rows, grp = [], ''
    for line in cut(t, '| Department |', 'No department matches').splitlines()[1:]:
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) == 1 and cells[0]:
            grp = cells[0]
            rows.append(f'<tr class="grp"><th colspan="3" scope="colgroup">{e(grp)}</th></tr>')
            continue
        if len(cells) != 3:
            continue
        dep, num, mail = cells
        dep = re.sub(r'([a-z)])([A-Z])', r'\1<br><small>\2', e(dep), count=1) + ('</small>' if re.search(r'[a-z)][A-Z]', dep) else '')
        nums = re.findall(r'(?:Mob: )?\d{3,5}-?\d{6,8}|\d{10}', num)
        num_h = '<br>'.join(f'<a href="tel:{n.replace("Mob: ", "").replace("-", "")}">{e(n)}</a>' for n in nums) if nums else '<span class="muted">-</span>'
        mails = re.findall(r'[\w.]+@[\w.]+?\.(?:org|com)', mail)
        mail_h = '<br>'.join(f'<a href="mailto:{m}">{m}</a>' for m in mails) if mails else '<span class="muted">-</span>'
        rows.append(f'<tr><td class="dep">{dep}</td><td data-label="Phone">{num_h}</td><td data-label="Email">{mail_h}</td></tr>')
    main = f'''<div class="tool-row"><label class="search">{ic("search")}<span class="sr-only">Search departments</span><input type="search" placeholder="Search departments, numbers or emails" data-search="#dir-t tbody tr:not(.grp)"></label></div>
<div class="tbl dir"><table id="dir-t"><caption class="sr-only">Department contacts</caption><thead><tr><th scope="col">Department</th><th scope="col">Phone</th><th scope="col">Email</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="empty-msg" hidden>No department matches your search.</p><p class="muted small">Library timing is 8 am to 8 pm. Timings can change.</p>
<h2 class="h-sec">Application forms</h2><ul class="course-list"><li><a href="http://bangaloreicai.org/downloads/itt.pdf">{ic("file")}<span>Branch application form (Vasanth Nagar)</span><small class="pdf">PDF</small></a></li><li><a href="http://bangaloreicai.org/downloads/ittsouth-1.pdf">{ic("file")}<span>South Centre application form (Basavanagudi)</span><small class="pdf">PDF</small></a></li></ul>'''
    body = hero('Branch contacts', [('Contact', 'contact.html'), ('Branch contacts', None)], 'Phone numbers and email addresses, department by department.', kick=BRANCH, tone='indigo') + layout(main, 'contact', 'branch-contacts.html') + f'''
<section class="events-sec" aria-labelledby="ce-h"><div class="wrap"><div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ce-h">Our centres</h2></div></div>{centres_html(maps=True)}</div></section>'''
    page('branch-contacts.html', f'Branch contacts | {BRANCH}', 'Department phone numbers and emails of ICAI Bengaluru Branch (SIRC).', 'contact', body)


def build_inner():
    about(); committee(); roll(); chairperson(); media(); gallery()
    events_page('members'); events_page('students'); mdp(); fnfe(); member_courses(); policies()
    sicasa(); sicasa_message(); itt_pages(); oc_gmcs()
    library(); tube(); live_tv()
    contact(); branch_contacts()
