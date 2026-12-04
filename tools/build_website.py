"""Builds the ICAI Bengaluru Branch (SIRC) main website into public/website/.

Plain HTML pages that share site.css and site.js, so the site deploys with the event portal on GitHub Pages
at <portal>/website/. Upcoming events come from the same file the portal uses (src/data/events.json).
Run:  python3 tools/build_website.py
All content is taken from bangaloreicai.org, bengaluru.icai.org and the branch's own material. Nothing is made up.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'public' / 'website'
BRANCH = 'ICAI Bengaluru Branch (SIRC)'
INST = 'The Institute of Chartered Accountants of India'
PORTAL = '../'  # the event portal sits one level up
OLD = 'https://bangaloreicai.org'
e = html.escape

# ---------- icons (Lucide shapes, inlined) ----------
P = {
    'phone': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    'mail': '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    'tv': '<rect x="2" y="7" width="20" height="15" rx="2"/><path d="m17 2-5 5-5-5"/>',
    'briefcase': '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    'login': '<path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><path d="m10 17 5-5-5-5"/><path d="M15 12H3"/>',
    'fb': '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    'yt': '<path d="M2.5 17a24 24 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.6 49.6 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24 24 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.6 49.6 0 0 1-16.2 0A2 2 0 0 1 2.5 17"/><path d="m10 15 5-3-5-3z"/>',
    'android': '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/>',
    'cal': '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/><path d="m9 16 2 2 4-4"/>',
    'chev': '<path d="m6 9 6 6 6-6"/>',
    'right': '<path d="m9 18 6-6-6-6"/>',
    'left': '<path d="m15 18-6-6 6-6"/>',
    'menu': '<path d="M4 6h16M4 12h16M4 18h16"/>',
    'mega': '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    'award': '<circle cx="12" cy="8" r="6"/><path d="M15.5 12.9 17 22l-5-3-5 3 1.5-9.1"/>',
    'badge': '<path d="M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76z"/><path d="m9 12 2 2 4-4"/>',
    'monitor': '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/><path d="m9 10 2 2 4-4"/>',
    'users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    'userplus': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6M22 11h-6"/>',
    'cap': '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
    'laptop': '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M2 20h20"/>',
    'cpu': '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/>',
    'compass': '<circle cx="12" cy="12" r="10"/><path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z"/>',
    'mic': '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M19 10a7 7 0 0 1-14 0M12 19v3"/>',
    'heart': '<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z"/>',
    'scale': '<path d="m16 16 3-8 3 8c-.9.7-1.9 1-3 1s-2.1-.3-3-1zM2 16l3-8 3 8c-.9.7-1.9 1-3 1s-2.1-.3-3-1z"/><path d="M7 21h10M12 3v18M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    'trend': '<path d="m22 7-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/>',
    'calc': '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M8 6h8M16 14v4M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01"/>',
    'file': '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z"/><path d="M14 2v5h5M16 13H8M16 17H8M10 9H8"/>',
    'globe': '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    'headset': '<path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3"/>',
    'book': '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
    'layers': '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>',
    'help': '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>',
    'pin': '<path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    'map': '<path d="M14.1 4.6 9.9 2.4a2 2 0 0 0-1.8 0L3.6 4.7A1 1 0 0 0 3 5.6v14.8a1 1 0 0 0 1.5.9l3.6-1.8a2 2 0 0 1 1.8 0l4.2 2.1a2 2 0 0 0 1.8 0l4.5-2.2a1 1 0 0 0 .6-.9V3.6a1 1 0 0 0-1.5-.9l-3.6 1.8a2 2 0 0 1-1.8 0zM9 2.4v15.2M15 6.4v15.2"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'pause': '<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>',
}


def ic(name, cls=''):
    fill = 'currentColor' if name == 'pause' else 'none'
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="{fill}" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P[name]}</svg>'


# ---------- content ----------
MENU = [
    ('About', 'about', [('About the branch', 'about.html'), ('Managing Committee', 'committee.html'),
                        ("Chairperson's desk", f'{OLD}/home/chairman_desk'), ('SIRC of ICAI', 'http://sircoficai.org/')]),
    ('Members', 'members', [('Events and CPE', 'index.html#events'), ('Event registration', PORTAL), ('Know your CPE hours', 'https://cpe.icai.org/'),
                            ('Tax Clinic', f'{OLD}/ca/taxclinic'), ('Career counselling', f'{OLD}/career/counselling'),
                            ('Become a branch member', f'{OLD}/ca/become_blore_branch_member'), ('Management Development', f'{OLD}/home/mdp')]),
    ('Students', 'students', [('SICASA events', f'{OLD}/sicasa/calenderEvents'), ('IT Training (ITT)', f'{OLD}/student/training'),
                              ('Advanced ITT', f'{OLD}/student/aitTraining'), ('Orientation Course', f'{OLD}/home/orientation_course'),
                              ('GMCS I and II', f'{OLD}/home/gmcs'), ('Find a mentor', 'http://mentors.bangaloreicai.org/'),
                              ('ICAI forms', 'https://icai.org/new_post.html?post_id=721&c_id=120')]),
    ('Resources', 'resources', [('Notice board', 'index.html#notices'), ('Newsletter', f'{OLD}/home/newsLetterDetails?id=12088'),
                                ('E-book', 'http://ebook.bangaloreicai.org/'), ('Live TV', f'{OLD}/home/livetv'), ('ICAI TV', 'https://icaitv.com/'),
                                ('Job portal', 'http://jobportal.bangaloreicai.org/'), ('Find a CA', 'http://canetworking.bangaloreicai.org/')]),
]

NOTICES = [
    ('Investiture ceremony of the 2026-27 office bearers', 'Watch the ceremony on the branch YouTube channel', 'https://www.youtube.com/watch?v=8fpXksWP5gw', True),
    ('Career counsellors wanted', 'Promote the CA course in schools and colleges. Rs 3,000 per session, plus conveyance for outstation sessions', 'mailto:blrcareercounseling@gmail.com', True),
    ('CABF benefits for members', 'What the Chartered Accountants Benevolent Fund offers', 'https://drive.google.com/file/d/1jGiaZcdqSg_3xN2Ja7RLI0paQnqDtjs7/view?usp=sharing', True),
    ('Write for the branch newsletter', 'Send original articles on industries such as banking, IT and healthcare', 'mailto:blrprogrammes@icai.org', False),
    ('Certificate courses: register your interest', 'Tell us which courses you would like the branch to run', 'https://docs.google.com/forms/d/e/1FAIpQLSfDfdOUY5twVwtuw6By__wwOaw-p04emt8w12ooTSfpwCjTMg/viewform', False),
    ('Student scholarship application form', 'Download the form and apply', 'https://drive.google.com/file/d/1kmAKT5NsVRseviVF3BhYnzDDTZZiXkv8/view?usp=sharing', False),
    ('Faculty for Orientation and MCS courses', 'The branch is recruiting faculty', 'https://drive.google.com/file/d/1aWW_aWWtNo8oZu-r5AcBathqLOWhphPp/view?usp=sharing', False),
]

COURSES = [
    ('IT Training (ITT)', '₹6,500', 'The 100 hour ICITSS IT course with module tests', f'{OLD}/student/training'),
    ('Advanced ITT', '₹7,500', 'ERP audit, IT controls, Excel for audit, databases', f'{OLD}/student/aitTraining'),
    ('Orientation Course', '₹7,000', 'Soft skills and orientation before articleship', f'{OLD}/home/orientation_course'),
    ('GMCS I and II', '₹7,000', 'Management and communication skills before qualifying', f'{OLD}/home/gmcs'),
]

HELP = {
    'member': ("I'm a member", [
        ('cal', 'Register for an event', 'Seminars, workshops and study circles', PORTAL),
        ('award', 'Know your CPE hours', 'Check your credits on the ICAI portal', 'https://cpe.icai.org/'),
        ('badge', 'Generate a UDIN', 'Create and verify document numbers', 'https://udin.icai.org/'),
        ('monitor', 'Self Service Portal', 'ICAI services for members and firms', 'https://eservices.icai.org/'),
        ('users', 'Join a study circle', 'Regular CPE meetings on current topics', f'{OLD}/member/events'),
        ('userplus', 'Become a branch member', 'For CAs from other branches working here', f'{OLD}/ca/become_blore_branch_member'),
    ]),
    'student': ("I'm a student", [
        ('cap', 'SICASA events', 'Seminars and programmes for students', f'{OLD}/sicasa/calenderEvents'),
        ('laptop', 'IT Training (ITT)', '15 days, ₹6,500', f'{OLD}/student/training'),
        ('cpu', 'Advanced ITT', '15 days, ₹7,500', f'{OLD}/student/aitTraining'),
        ('compass', 'Orientation Course', '15 days, ₹7,000', f'{OLD}/home/orientation_course'),
        ('mic', 'GMCS I and II', '15 days, ₹7,000', f'{OLD}/home/gmcs'),
        ('heart', 'Find a mentor', 'Guidance from experienced CAs', 'http://mentors.bangaloreicai.org/'),
    ]),
    'other': ('Everyone else', [
        ('compass', 'Career counselling', 'Learn about becoming a CA', f'{OLD}/career/counselling'),
        ('scale', 'Tax Clinic', 'Free answers on income tax, GST and customs', f'{OLD}/ca/taxclinic'),
        ('search', 'Find a CA', 'Search members by area and specialisation', 'http://canetworking.bangaloreicai.org/'),
        ('trend', 'Management Development', 'Programmes for corporates and executives', f'{OLD}/home/mdp'),
        ('calc', 'Finance for Non-Finance Executives', 'Weekend course for professionals', f'{OLD}/home/fnfe'),
        ('briefcase', 'Job portal', 'Articleship, assistant and qualified CA roles', 'http://jobportal.bangaloreicai.org/'),
    ]),
}

QUICK = [('globe', 'ICAI', 'https://www.icai.org/'), ('headset', 'ICAI Call Sahayata', 'https://icai-call-sahayata.icai.org/'),
         ('monitor', 'Self Service Portal', 'https://eservices.icai.org/'), ('book', 'Digital Learning Hub', 'https://learning.icai.org/iDH/icai/'),
         ('layers', 'eServices', 'https://www.icai.org/eservices.shtml'), ('badge', 'UDIN', 'https://udin.icai.org/'),
         ('file', 'CDS', 'https://cds.icai.org/#/'), ('help', 'eSahaayataa', 'https://help.icai.org/'), ('tv', 'ICAI TV', 'https://icaitv.com/')]

# Office bearers and members, as listed on bengaluru.icai.org (names and roles only)
BEARERS = [('Kavitha Paramesh', 'Chairperson'), ('Tuppad Virupakshappa Muppanna', 'Vice-Chairman'), ('Shripad Hulgol Narayan', 'Secretary'),
           ('Nischal Reniguntla Badarinath', 'Treasurer'), ('Vinod Garg', 'Chairman, SICASA')]
MEMBERS = [('Shree Raksha', 'Member'), ('Chandra Prakash Jain T G T', 'Member'), ('Raghavendra Hegde', 'Member')]

CENTRES = [
    ('Vasanth Nagar (ICAI Bhawan)', 'ICAI Bhawan, 16/O Millers Tank Bed Area, Vasanth Nagar, Bengaluru 560052', '',
     'https://www.google.com/maps/search/?api=1&query=ICAI%20Bhawan%2C%2016%20Millers%20Tank%20Bed%20Area%2C%20Vasanth%20Nagar%2C%20Bengaluru%20560052'),
    ('Basavanagudi (South Centre)', 'Sanjay Towers, 216 Subbarama Chetty Road, Basavanagudi, Bengaluru 560004', '',
     'https://www.google.com/maps/search/?api=1&query=Sanjay%20Towers%2C%20216%20Subbarama%20Chetty%20Road%2C%20Basavanagudi%2C%20Bengaluru%20560004'),
    ('Race Course Road Centre', '29/1 Race Course Road, Gandhi Nagar, Bengaluru 560002', '',
     'https://www.google.com/maps/search/?api=1&query=29/1%20Race%20Course%20Road%2C%20Gandhi%20Nagar%2C%20Bengaluru%20560002'),
]

ABOUT = [
    'The Bengaluru Branch of the Institute of Chartered Accountants of India (ICAI) was established on 1 April 1962, by Notification No. 1-CA (24/61) dated 19 March 1962. It has grown steadily in stature and influence and is the largest branch of ICAI.',
    'From an initial membership of 110, it has grown into a community of over 20,000 members and more than 40,000 Chartered Accountancy students. The branch works under the Southern India Regional Council (SIRC), Chennai.',
    'Through conferences, seminars, workshops, teleconferences and study circle meetings, the branch gives members a place to learn, discuss and keep up with new areas of practice. Its focus on knowledge, ethics and professional responsibility has earned it recognition as the Best Branch in the country many times.',
]


PHOTOS = {'Kavitha Paramesh': 'img/kavitha-paramesh-sq.jpg'}


def avatar(name):
    if name in PHOTOS:
        return f'<div class="p-av has-photo" aria-hidden="true"><img src="{PHOTOS[name]}" alt="" width="320" height="320" loading="lazy"></div>'
    return f'<div class="p-av" aria-hidden="true">{initials(name)}</div>'


def initials(name):
    parts = [p for p in name.replace('.', ' ').split() if p[0].isalpha()]
    return (parts[0][0] + parts[-1][0]).upper() if len(parts) > 1 else parts[0][:2].upper()


# ---------- shared page parts ----------
def head(title, desc):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#2C3A92">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:site_name" content="{BRANCH}">
<link rel="icon" href="favicon.ico">
<link rel="preload" href="fonts/manrope-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>'''


def topbar(active):
    items = []
    for label, key, links in MENU:
        drop = ''.join(f'<li><a href="{e(h)}">{e(t)}</a></li>' for t, h in links)
        cur = ' aria-current="page"' if key == active else ''
        items.append(f'<li class="has-drop"><button class="nav-top" type="button" aria-expanded="false"{cur}>{label}{ic("chev")}</button><ul class="drop">{drop}</ul></li>')
    cur = ' aria-current="page"' if active == 'contact' else ''
    items.append(f'<li><a class="nav-top" href="contact.html"{cur}>Contact</a></li>')
    return f'''
<div class="util"><div class="wrap">
  <div class="util-l"><a href="tel:+918043944868">{ic("phone")}080 4394 4868</a><a href="mailto:bengaluru@icai.org">{ic("mail")}bengaluru@icai.org</a></div>
  <div class="util-r">
    <a href="index.html#events">Upcoming events <span class="badge" data-count="open">0</span></a>
    <a href="{OLD}/home/livetv">{ic("tv")}Live TV</a>
    <a href="http://jobportal.bangaloreicai.org/">{ic("briefcase")}Job portal</a>
    <a class="ssp" href="https://eservices.icai.org/">{ic("login")}SSP Login</a>
    <span class="soc"><a href="https://www.facebook.com/bangaloreicai/" aria-label="Facebook">{ic("fb")}</a><a href="https://www.youtube.com/channel/UC3P24xZySPcyEz3YJmw3qQQ" aria-label="YouTube">{ic("yt")}</a></span>
  </div>
</div></div>
<header class="head">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="{BRANCH}, home">
      <img src="img/icai-emblem.png" alt="ICAI emblem" width="66" height="64">
      <span class="divider" aria-hidden="true"></span>
      <span class="brand-text"><b>{BRANCH}</b><span>{INST}</span></span>
    </a>
    <nav class="nav" aria-label="Main">
      <ul>{"".join(items)}</ul>
      <a class="btn btn-primary nav-cta" href="{PORTAL}">{ic("cal")}Register for events</a>
    </nav>
    <a class="btn btn-primary head-cta" href="{PORTAL}">{ic("cal")}Register</a>
    <button class="burger" type="button" aria-label="Menu" aria-expanded="false">{ic("menu")}</button>
  </div>
</header>'''


def footer():
    quick = [('About the branch', 'about.html'), ('Managing Committee', 'committee.html'), ('Event registration', PORTAL),
             ('Newsletter', f'{OLD}/home/newsLetterDetails?id=12088'), ('Grievance cell', f'{OLD}/home/suggestion'), ('Contact us', 'contact.html')]
    more = [('SSP Login', 'https://eservices.icai.org/'), ('Live TV', f'{OLD}/home/livetv'), ('Job portal', 'http://jobportal.bangaloreicai.org/'),
            ('E-book', 'http://ebook.bangaloreicai.org/'), ('ICAI TV', 'https://icaitv.com/'), ('SIRC of ICAI', 'http://sircoficai.org/')]
    li = lambda xs: ''.join(f'<li><a href="{e(h)}">{e(t)}</a></li>' for t, h in xs)
    return f'''
<footer class="foot">
  <div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div>
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <div class="foot-logos"><img src="img/icai-emblem.png" alt="ICAI emblem" width="58" height="56"><img src="img/ca-india.png" alt="CA India" width="75" height="56"></div>
        <p class="foot-name">{BRANCH}<span>{INST}</span></p>
        <address>ICAI Bhawan, 16/O Millers Tank Bed Area,<br>Vasanth Nagar, Bengaluru 560052<br>
        <a href="tel:+918043944868">080 4394 4868</a> / 876<br><a href="mailto:bengaluru@icai.org">bengaluru@icai.org</a></address>
        <div class="soc"><a href="https://www.facebook.com/bangaloreicai/" aria-label="Facebook">{ic("fb")}</a><a href="https://www.youtube.com/channel/UC3P24xZySPcyEz3YJmw3qQQ" aria-label="YouTube">{ic("yt")}</a><a href="https://play.google.com/store/apps/details?id=com.bangaloreicai.app" aria-label="Android app">{ic("android")}</a></div>
      </div>
      <div><h3>Quick links</h3><ul>{li(quick)}</ul></div>
      <div><h3>More</h3><ul>{li(more)}</ul></div>
      <div><h3>Branch newsletter</h3><p>Monthly news and upcoming programmes, by email.</p>
        <form class="nl-form" novalidate><label class="sr-only" for="nl-email">Email address</label><input id="nl-email" name="email" type="email" placeholder="Your email address" autocomplete="email"><button class="btn btn-primary" type="submit">Sign up</button></form>
        <p class="nl-msg" role="status"></p>
      </div>
    </div>
    <div class="foot-bottom"><span>&copy; 2026 {BRANCH}</span><span>Under the Southern India Regional Council of {INST}</span></div>
  </div>
</footer>'''


def page(name, title, desc, active, body, events=False):
    data = ''
    if True:
        evs = json.loads((ROOT / 'src' / 'data' / 'events.json').read_text())
        keep = ['id', 'title', 'startDate', 'endDate', 'startTime', 'endTime', 'venue', 'categories', 'cpeHours', 'status', 'closesAt']
        slim = [{k: ev.get(k) for k in keep if ev.get(k) not in (None, '')} for ev in evs]
        data = f'<script>window.SITE_PORTAL={json.dumps(PORTAL)};window.SITE_EVENTS={json.dumps(slim, ensure_ascii=False)};</script>\n'
    doc = head(title, desc) + topbar(active) + f'\n<main id="main">\n{body}\n</main>' + footer() + f'\n{data}<script src="site.js" defer></script>\n</body>\n</html>\n'
    assert chr(0x2014) not in doc and chr(0x2013) not in doc, 'long dash found'
    (OUT / name).write_text(doc)


# ---------- home ----------
def home():
    ticker = ''.join(f'<a href="{e(h)}">{e(t)}</a>' for t, _, h, _ in NOTICES[:5])
    tasks = []
    tabs = []
    for i, (key, (label, items)) in enumerate(HELP.items()):
        tabs.append(f'<button role="tab" id="t-{key}" aria-controls="p-{key}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{e(label)}</button>')
        cards = ''.join(f'<a class="task{" student" if key == "student" else ""}" href="{e(h)}"><span class="ic">{ic(icon)}</span><span><b>{e(t)}</b><small>{e(s)}</small></span></a>' for icon, t, s, h in items)
        tasks.append(f'<div class="tasks" role="tabpanel" id="p-{key}" aria-labelledby="t-{key}"{"" if i == 0 else " hidden"}>{cards}</div>')
    notices = ''.join(f'<li><a href="{e(h)}"><span class="ic">{ic("mega")}</span><span><b>{e(t)}</b>{"<span class=new>New</span>" if new else ""}<small>{e(s)}</small></span>{ic("right", "chev")}</a></li>' for t, s, h, new in NOTICES)
    courses = ''.join(f'<li><a href="{e(h)}"><b>{e(t)}</b><span class="fee">{f}</span><small>{e(s)}</small><small class="dur">15 days</small></a></li>' for t, f, s, h in COURSES)
    quick = ''.join(f'<a href="{e(h)}"><span class="ic">{ic(icon)}</span>{e(t)}</a>' for icon, t, h in QUICK)
    people = ''.join(f'<div class="person">{avatar(n)}<b>CA. {e(n)}</b><span>{e(r)}</span></div>' for n, r in BEARERS)
    centres = ''.join(f'<div class="centre"><span class="pin">{ic("pin")}</span><h3>{e(n)}</h3><p>{e(a)}</p><a class="more" href="{e(m)}">Get directions {ic("right")}</a></div>' for n, a, _, m in CENTRES)
    body = f'''
<div class="ticker"><div class="wrap">
  <span class="tk-label">{ic("mega")}Latest</span>
  <div class="tk-view"><div class="tk-track">{ticker}</div></div>
  <a class="tk-all" href="#notices">All notices</a>
</div></div>

<section class="slider" aria-roledescription="carousel" aria-label="Highlights">
  <div class="slides">
    <div class="slide s-welcome on" aria-roledescription="slide" aria-label="1 of 4, Welcome">
      <div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div><div class="grid-bg" aria-hidden="true"></div>
      <div class="wrap">
        <div>
          <span class="s-kick">Since 1962, the largest branch of ICAI</span>
          <h1>Bengaluru's home for chartered accountants</h1>
          <p class="s-text">Seminars, study circles, CPE and student courses from ICAI Bengaluru Branch (SIRC).</p>
          <div class="s-btns"><a class="btn btn-grad" href="#events">See upcoming events</a><a class="btn btn-glass" href="https://cpe.icai.org/">Check your CPE hours</a></div>
        </div>
        <div class="art"><div class="orbit" aria-hidden="true"></div><div class="week glass"><h2>Coming up</h2><ul id="week-list"></ul></div></div>
      </div>
    </div>
    <div class="slide s-news" aria-roledescription="slide" aria-label="2 of 4, Newsletter">
      <div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div><div class="grid-bg" aria-hidden="true"></div>
      <div class="wrap">
        <div>
          <span class="s-kick">Branch newsletter</span>
          <p class="s-title">The November 2026 issue is out</p>
          <p class="s-text">Read this month's branch newsletter, or browse past issues.</p>
          <div class="s-btns"><a class="btn btn-grad" href="{OLD}/home/newsLetterDetails?id=12088">Read the newsletter</a><a class="btn btn-glass" href="{OLD}/home/newsLetterDetails?id=12088">Past issues</a></div>
        </div>
        <div class="art" aria-hidden="true">
          <div class="cover cover-1 glass"><small>Branch newsletter</small><b>October</b><i>2026</i><div class="bars"><span></span><span></span><span></span></div></div>
          <div class="cover cover-2 glass"><small>Branch newsletter</small><b>November</b><i>2026</i><div class="bars"><span></span><span></span><span></span></div></div>
        </div>
      </div>
    </div>
    <div class="slide s-wofa" aria-roledescription="slide" aria-label="3 of 4, WOFA 2026">
      <div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div><div class="grid-bg" aria-hidden="true"></div>
      <div class="wrap">
        <div>
          <span class="s-kick">World Forum of Accountants</span>
          <p class="s-title">WOFA 2026 in Visakhapatnam</p>
          <p class="s-text">16 to 18 December 2026 at the ICAI Convention Arena, Rushikonda, Visakhapatnam. Passes are on ICAI's WOFA website.</p>
          <div class="s-btns"><a class="btn btn-grad" href="https://wofa.icai.org/register/pass">Get your pass</a></div>
        </div>
        <div class="art"><figure class="banner glass"><img src="img/wofa-2026-banner.jpg" alt="WOFA 2026 banner: World Forum of Accountants, 16 to 18 December 2026, ICAI Convention Arena, Visakhapatnam" width="1400" height="594" loading="lazy"></figure></div>
      </div>
    </div>
    <div class="slide s-team" aria-roledescription="slide" aria-label="4 of 4, Office bearers">
      <div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div><div class="grid-bg" aria-hidden="true"></div>
      <div class="wrap">
        <div>
          <span class="s-kick">Managing Committee, 2026-27</span>
          <p class="s-title">Meet your new office bearers</p>
          <p class="s-text">CA. Kavitha Paramesh is the Chairperson of the branch for 2026-27.</p>
          <div class="s-btns"><a class="btn btn-grad" href="committee.html">Meet the committee</a><a class="btn btn-glass" href="https://www.youtube.com/watch?v=8fpXksWP5gw">Watch the investiture</a></div>
        </div>
        <div class="art" aria-hidden="true"><div class="team">
          <span class="av av-sm av-1">TM</span><span class="av av-sm av-2">SN</span><span class="av av-lg has-photo"><img src="img/kavitha-paramesh-sq.jpg" alt="" width="320" height="320" loading="lazy"></span><span class="av av-sm av-3">NB</span><span class="av av-sm av-4">VG</span>
        </div></div>
      </div>
    </div>
  </div>
  <div class="s-bar"><div class="wrap"><div class="s-bar-in glass">
    <div class="s-tabs" aria-label="Choose a highlight">
      <button type="button" aria-selected="true">Welcome</button><button type="button" aria-selected="false">Newsletter</button><button type="button" aria-selected="false">WOFA 2026</button><button type="button" aria-selected="false">Office bearers</button>
    </div>
    <div class="s-ctrl">
      <button class="prev" type="button" aria-label="Previous slide">{ic("left")}</button>
      <button class="pause" type="button" aria-label="Pause slides"></button>
      <button class="next" type="button" aria-label="Next slide">{ic("right")}</button>
    </div>
  </div></div></div>
  <div class="s-progress" aria-hidden="true"><i></i></div>
</section>

<section class="help-sec" aria-labelledby="help-h">
  <div class="wrap help">
    <div>
      <span class="rule" aria-hidden="true"></span>
      <h2 id="help-h">How can we help you today?</h2>
      <div class="help-tabs" role="tablist" aria-label="Who are you" data-tabs>{"".join(tabs)}</div>
    </div>
    <div>{"".join(tasks)}</div>
  </div>
</section>

<section class="events-sec" id="events" aria-labelledby="ev-h">
  <div class="wrap ev-grid">
    <div>
      <div class="sec-head">
        <div><span class="rule" aria-hidden="true"></span><h2 id="ev-h">Upcoming events</h2><p>Fees, CPE hours and seats are on each event page.</p></div>
        <div class="seg" role="tablist" aria-label="Events for" data-tabs>
          <button role="tab" id="et-m" aria-controls="ev-members" aria-selected="true">Members <span class="cnt" data-count="members">0</span></button>
          <button role="tab" id="et-s" aria-controls="ev-students" aria-selected="false" tabindex="-1">Students <span class="cnt" data-count="students">0</span></button>
        </div>
      </div>
      <ul class="ev-list" id="ev-members" role="tabpanel" aria-labelledby="et-m"></ul>
      <ul class="ev-list" id="ev-students" role="tabpanel" aria-labelledby="et-s" hidden></ul>
      <p class="ev-note"><span>Register up to 5 people in one go, with your firm's GST details on the invoice.</span><a class="more" href="{PORTAL}">All events {ic("right")}</a></p>
    </div>
    <aside class="side">
      <div class="card"><h3>ICAI quick links</h3><div class="ql">{quick}</div></div>
      <div class="card"><h3>Need help?</h3><ul class="helpl">
        <li><a href="tel:+918043944868">{ic("phone")}Call 080 4394 4868</a></li>
        <li><a href="mailto:bengaluru@icai.org">{ic("mail")}bengaluru@icai.org</a></li>
        <li><a href="https://help.icai.org/">{ic("help")}Raise a query on eSahaayataa</a></li>
      </ul></div>
    </aside>
  </div>
</section>

<section class="chair" aria-labelledby="chair-h">
  <div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div>
  <div class="wrap">
    <div class="chair-av has-photo" aria-hidden="true"><img src="img/kavitha-paramesh.jpg" alt="" width="560" height="700" loading="lazy"></div>
    <div class="chair-card glass">
      <small id="chair-h">From the Chairperson</small>
      <blockquote>Work is accomplished through effort, not by wishing alone.</blockquote>
      <p class="who"><b>CA. Kavitha Paramesh</b>, Chairperson, 2026-27</p>
      <div class="s-btns"><a class="btn btn-light" href="{OLD}/home/chairman_desk">Chairperson's message</a><a class="btn btn-outline-light" href="committee.html">Meet the committee</a></div>
    </div>
  </div>
</section>

<section class="stats" aria-label="The branch in numbers">
  <div class="wrap">
    <div class="stat"><b data-to="1962" data-plain>1962</b><span>Year the branch was founded</span></div>
    <div class="stat"><b data-to="20000" data-suffix="+">20,000+</b><span>Members</span></div>
    <div class="stat"><b data-to="40000" data-suffix="+">40,000+</b><span>CA students</span></div>
    <div class="stat"><b data-to="3">3</b><span>Centres across the city</span></div>
  </div>
</section>

<section id="notices" aria-labelledby="nb-h">
  <div class="wrap">
    <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="nb-h">News and notices</h2><p>Announcements, calls for applications, forms and the branch newsletter.</p></div></div>
    <div class="nc">
      <div>
        <div class="newsl"><div><small>Branch newsletter</small><h3>The November 2026 issue is out</h3><p>Read this month's branch newsletter.</p></div><a class="btn btn-primary" href="{OLD}/home/newsLetterDetails?id=12088">Read it</a></div>
        <ul class="notices">{notices}</ul>
      </div>
      <div class="courses">
        <h3>Courses for CA students</h3>
        <p>Mandatory training at the branch's Bengaluru centres.</p>
        <ul>{courses}</ul>
        <p class="foot">Registration and certificates are on ICAI's <a href="https://www.icaionlineregistration.org/">online registration portal</a>.</p>
      </div>
    </div>
  </div>
</section>

<section class="people-sec" aria-labelledby="ob-h">
  <div class="wrap">
    <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ob-h">Office bearers, 2026-27</h2><p>The Managing Committee leads the branch's programmes and services.</p></div><a class="more" href="committee.html">Full Managing Committee {ic("right")}</a></div>
    <div class="people">{people}</div>
  </div>
</section>

<section aria-labelledby="ct-h">
  <div class="wrap">
    <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ct-h">Our centres</h2><p>Three centres across Bengaluru for members and students.</p></div><a class="more" href="contact.html">Contact the branch {ic("right")}</a></div>
    <div class="centres">{centres}</div>
  </div>
</section>'''
    page('index.html', f'{BRANCH} | {INST}', 'The largest branch of ICAI: seminars, study circles, CPE, student courses and notices for chartered accountants in Bengaluru.', 'home', body, events=True)


def band(title, crumb, intro):
    return f'''<div class="band"><div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div><div class="grid-bg" aria-hidden="true"></div><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><span>{e(crumb)}</span></nav><h1>{e(title)}</h1><p>{e(intro)}</p></div></div>'''


def about():
    prose = ''.join(f'<p>{e(p)}</p>' for p in ABOUT)
    do = [('cal', 'Seminars and conferences', 'One day and half day programmes on current areas of practice.', 'index.html#events'),
          ('users', 'Study circles', 'Regular CPE meetings on current topics.', f'{OLD}/member/events'),
          ('cap', 'Student training', 'ITT, Advanced ITT, Orientation and GMCS courses at the branch centres.', f'{OLD}/student/training'),
          ('heart', 'SICASA', 'Seminars and programmes for CA students.', f'{OLD}/sicasa/calenderEvents'),
          ('compass', 'Career counselling', 'Sessions in schools and colleges about the CA course.', f'{OLD}/career/counselling'),
          ('scale', 'Tax Clinic', 'Free answers on income tax, GST and customs.', f'{OLD}/ca/taxclinic')]
    cards = ''.join(f'<a class="task" href="{e(h)}"><span class="ic">{ic(icon)}</span><span><b>{e(t)}</b><small>{e(s)}</small></span></a>' for icon, t, s, h in do)
    centres = ''.join(f'<div class="centre"><span class="pin">{ic("pin")}</span><h3>{e(n)}</h3><p>{e(a)}</p><a class="more" href="{e(m)}">Get directions {ic("right")}</a></div>' for n, a, _, m in CENTRES)
    body = band('About the branch', 'About the branch', 'The largest branch of ICAI, serving chartered accountants and CA students in Bengaluru since 1962.') + f'''
<section aria-labelledby="hist-h"><div class="wrap split">
  <div><span class="rule" aria-hidden="true"></span><h2 id="hist-h">Our story</h2><div class="prose" style="margin-top:18px">{prose}</div></div>
  <ul class="facts" aria-label="Key facts">
    <li><b>1962</b><span>Set up on 1 April 1962</span></li>
    <li><b>110</b><span>Members when the branch started</span></li>
    <li><b>20,000+</b><span>Members today</span></li>
    <li><b>40,000+</b><span>Chartered Accountancy students</span></li>
    <li><b>SIRC</b><span>Works under the Southern India Regional Council, Chennai</span></li>
  </ul>
</div></section>
<section class="events-sec" aria-labelledby="do-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="do-h">What the branch does</h2><p>Learning and support for members, students and the public.</p></div></div>
  <div class="do">{cards}</div>
</div></section>
<section aria-labelledby="ce-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ce-h">Our centres</h2></div><a class="more" href="contact.html">Contact the branch {ic("right")}</a></div>
  <div class="centres">{centres}</div>
</div></section>'''
    page('about.html', f'About the branch | {BRANCH}', 'History of ICAI Bengaluru Branch (SIRC), set up in 1962, and what it does for members and students.', 'about', body)


def committee():
    bear = ''.join(f'<div class="person">{avatar(n)}<b>CA. {e(n)}</b><span>{e(r)}</span></div>' for n, r in BEARERS)
    mem = ''.join(f'<div class="person">{avatar(n)}<b>CA. {e(n)}</b><span>{e(r)}</span></div>' for n, r in MEMBERS)
    body = band('Managing Committee, 2026-27', 'Managing Committee', 'The elected committee that runs the branch, its programmes and its services for the year.') + f'''
<section class="chair compact" aria-labelledby="chair-h">
  <div class="blobs" aria-hidden="true"><i></i><i></i><i></i></div>
  <div class="wrap">
    <div class="chair-av has-photo" aria-hidden="true"><img src="img/kavitha-paramesh.jpg" alt="" width="560" height="700" loading="lazy"></div>
    <div class="chair-card glass">
      <small id="chair-h">Chairperson, 2026-27</small>
      <blockquote>Work is accomplished through effort, not by wishing alone.</blockquote>
      <p class="who"><b>CA. Kavitha Paramesh</b></p>
      <div class="s-btns"><a class="btn btn-light" href="{OLD}/home/chairman_desk">Chairperson's message</a><a class="btn btn-outline-light" href="https://www.youtube.com/watch?v=8fpXksWP5gw">Watch the investiture</a></div>
    </div>
  </div>
</section>
<section aria-labelledby="ob-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ob-h">Office bearers</h2></div></div>
  <div class="people">{bear}</div>
</div></section>
<section class="people-sec" aria-labelledby="mm-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="mm-h">Committee members</h2></div></div>
  <div class="people">{mem}</div>
  <p class="people-note">Names and roles as listed by ICAI on <a href="https://bengaluru.icai.org/ClntAbout/Office_Bearers">bengaluru.icai.org</a>. Photos will be added once the branch shares them.</p>
</div></section>'''
    page('committee.html', f'Managing Committee | {BRANCH}', 'Office bearers and members of the Managing Committee of ICAI Bengaluru Branch (SIRC) for 2026-27.', 'about', body)


def contact():
    centres = ''.join(f'<div class="centre"><span class="pin">{ic("pin")}</span><h3>{e(n)}</h3><p>{e(a)}</p>{f'<p>{e(d)}</p>' if d else ''}<a class="more" href="{e(m)}">Get directions {ic("right")}</a></div>' for n, a, d, m in CENTRES)
    body = band('Contact the branch', 'Contact', 'Call, email or visit us. For questions about an ICAI service, eSahaayataa is often the quickest way.') + f'''
<section aria-labelledby="c-h"><div class="wrap contact-grid">
  <div class="card">
    <h3 id="c-h">Main office</h3>
    <ul class="cinfo">
      <li>{ic("pin")}<span><b>ICAI Bhawan</b>16/O Millers Tank Bed Area, Vasanth Nagar, Bengaluru 560052</span></li>
      <li>{ic("phone")}<span><b>Phone</b><a href="tel:+918043944868">080 4394 4868</a> / 876</span></li>
      <li>{ic("mail")}<span><b>Email</b><a href="mailto:bengaluru@icai.org">bengaluru@icai.org</a></span></li>
      <li>{ic("clock")}<span><b>Before you visit</b>Please call ahead to check office timings and holidays.</span></li>
    </ul>
  </div>
  <div class="card">
    <h3>Other ways to reach us</h3>
    <ul class="helpl">
      <li><a href="https://help.icai.org/">{ic("help")}Raise a query on eSahaayataa</a></li>
      <li><a href="https://icai-call-sahayata.icai.org/">{ic("headset")}ICAI Call Sahayata</a></li>
      <li><a href="{OLD}/home/suggestion">{ic("file")}Grievance cell</a></li>
      <li><a href="mailto:blrprogrammes@icai.org">{ic("mail")}Programmes and newsletter: blrprogrammes@icai.org</a></li>
      <li><a href="mailto:blrcareercounseling@gmail.com">{ic("compass")}Career counselling: blrcareercounseling@gmail.com</a></li>
    </ul>
  </div>
</div></section>
<section class="events-sec" aria-labelledby="ce-h"><div class="wrap">
  <div class="sec-head"><div><span class="rule" aria-hidden="true"></span><h2 id="ce-h">Our centres</h2><p>Open Google Maps for directions to each centre.</p></div></div>
  <div class="centres">{centres}</div>
</div></section>'''
    page('contact.html', f'Contact | {BRANCH}', 'Address, phone, email and centres of ICAI Bengaluru Branch (SIRC).', 'contact', body)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    home()
    about()
    committee()
    contact()
    print('built', sorted(p.name for p in OUT.glob('*.html')))
