# Portfolio builder: creates index.html for hamza2-2.github.io
# Run: python build_portfolio.py   (needs fonttools, uharfbuzz and Node.js)
import html
import pathlib
import re
import subprocess

from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path

import build_profile as data

# Paths
TOOLS = pathlib.Path(__file__).resolve().parent
WEB = TOOLS / "web"
OUT = TOOLS.parent.parent / "portfolio-site" / "index.html"
PHOTO = "assets/profile.jpg"

# Colours: one indigo accent on white and slate
C = dict(page="#ffffff", band="#f8fafc", line="#e2e8f0", ink="#0f172a", body="#475569", primary="#4f46e5",
         dark="#4338ca", tint="#eef2ff", edge="#c7d2fe")

# Introduction
NAME = "Hamza Afzal"
DESCRIPTION = (f"{NAME}. {data.ROLE}. Lab Instructor at Bahria University Islamabad. "
               f"{data.OPEN_TO}. {data.LOCATION}.")

# About
ABOUT = ("I am a computer science graduate and MERN developer with hands-on experience in full-stack "
         "engineering, applied machine learning and research-grade project work. I now teach programming "
         "labs at Bahria University Islamabad.")

# What I do: icon, title, text
SERVICES = [
    ("app-window", "Web and mobile apps", "Front ends, APIs and databases, from sign-in screens to admin dashboards."),
    ("brain-circuit", "Machine learning", "Models for video, audio, images and text, with working apps around them."),
    ("presentation", "Teaching", "Programming labs where students practise, get feedback and debug their work."),
]

# Experience: role, organisation, dates (empty if unknown), icon, duties
EXPERIENCE = [
    ("Lab Instructor", "Bahria University Islamabad", "Aug 2026 to present", "presentation", [
        "Run hands-on programming and software development labs for undergraduate computer science students.",
        "Mark lab assignments, give feedback and help students debug their project work."]),
    ("Oracle ERP Backend Developer", "Al-Shifa Trust Eye Hospital", "", "database", []),
    ("Backend AI Engineering Intern", "FlyRank AI, remote", "Jul 2026 to Aug 2026", "brain-circuit", [
        "Joined a structured AI engineering internship on AI-assisted development workflows.",
        "Set up an AI toolchain and reviewed existing workflows for steps to automate."]),
    ("GitHub SEO and Community Intern", "Ninjas Code Pvt Ltd", "Feb 2025 to Apr 2025", "folder-git-2", [
        "Triaged, labelled and routed issues and feature requests through a standard review process.",
        "Improved README files, topics and metadata, and used repository analytics to find where "
        "contributors dropped off."]),
    ("Software Engineering Intern", "HighMark Technologies Pvt Ltd", "Jul 2024 to Aug 2024", "code-xml", [
        "Rewrote slow SQL queries and added indexes in Microsoft SQL Server.",
        "Checked report outputs against expected results and recorded mismatches for the engineering team."]),
]

# Education and certificates
DEGREE = ("BS Computer Science", "Bahria University Islamabad")
COURSES = ["Data Structures and Algorithms", "Design and Analysis of Algorithms", "Computer Networks",
           "Software Engineering", "Web Engineering", "Database Systems", "Artificial Intelligence",
           "Data Science"]
CERTIFICATES = [
    ("Machine Learning Specialization", "DeepLearning.AI and Stanford University", "2024"),
    ("Python Programming", "FAST University", "2024"),
    ("Communication and Leadership Skills", "Berkshire Global Education", "2017"),
]

# Contact cards: icon, title, text, link
CONTACTS = [
    ("si:gmail", "Email", data.EMAIL, f"mailto:{data.EMAIL}"),
    ("si:linkedin", "LinkedIn", "in/hamza-afzal-754856253", data.LINKEDIN),
    ("si:github", "GitHub", "Hamza2-2", data.GITHUB),
]

# Menu: section id, label, icon
MENU = [("about", "About", "user-round"), ("skills", "Skills", "layers"), ("experience", "Experience", "briefcase"),
        ("projects", "Projects", "folder-git-2"), ("education", "Education", "graduation-cap")]

# Shared classes
WRAP = "mx-auto w-full max-w-5xl px-4 sm:px-6"
FOCUS = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
CARD = "rounded-2xl border border-line bg-white shadow-soft"
LIFT = "transition duration-300 hover:-translate-y-1 hover:border-primary hover:shadow-lift"
TILE = "grid size-11 shrink-0 place-items-center rounded-xl bg-tint text-primary-dark"
BUTTON = ("inline-flex h-12 items-center gap-2 rounded-full bg-primary px-4 sm:px-6 font-semibold text-white shadow-soft "
          f"transition hover:bg-primary-dark hover:shadow-lift {FOCUS}")
BUTTON_PLAIN = ("inline-flex h-12 items-center gap-2 rounded-full border border-line bg-white px-4 sm:px-6 font-semibold "
                f"text-ink transition hover:border-primary hover:text-primary-dark {FOCUS}")


def esc(text):
    return html.escape(text, quote=True)


# Brand and line icons as inline SVG
def icon(key, classes, fit=False):
    kind, name = key.split(":") if ":" in key else ("lu", key)
    source = (data.ICONS / f"{kind}-{name}.svg").read_text(encoding="utf-8")
    if kind == "si":
        paths = re.findall(r'<path d="([^"]+)"', source)
        view = "0 0 24 24"
        if fit:
            pen = BoundsPen(None)
            for d in paths:
                parse_path(d, pen)
            x0, y0, x1, y1 = pen.bounds
            view = f"{x0:.2f} {y0:.2f} {x1 - x0:.2f} {y1 - y0:.2f}"
        body = "".join(f'<path d="{d}"/>' for d in paths)
        return (f'<svg viewBox="{view}" fill="currentColor" class="{classes}" '
                f'style="color:{data.brand_colour(name)}" aria-hidden="true">{body}</svg>')
    body = " ".join(re.search(r"<svg[^>]*>(.*)</svg>", source, re.S).group(1).split())
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" class="{classes}" aria-hidden="true">{body}</svg>')


# Navigation bar
def header():
    desktop = "".join(
        f'<li><a href="#{slug}" data-link="{slug}" class="nav-link relative z-10 flex items-center gap-2 rounded-xl '
        f'px-3 py-2 text-sm font-medium hover:text-ink {FOCUS}">{icon(key, "size-4")}{label}</a></li>'
        for slug, label, key in MENU)
    phone = "".join(
        f'<li><a href="#{slug}" data-link="{slug}" class="nav-link flex items-center gap-3 rounded-xl px-3 py-3 '
        f'text-sm font-medium hover:bg-band {FOCUS}">{icon(key, "size-4")}{label}</a></li>'
        for slug, label, key in MENU)
    return f"""<!-- Navigation bar -->
<header class="fixed inset-x-0 top-0 z-30 px-3 pt-3">
<nav aria-label="Main" class="relative mx-auto flex h-14 max-w-5xl items-center justify-between gap-2 rounded-2xl border border-line bg-white/90 px-2 shadow-lift backdrop-blur-md sm:px-2.5">
<a href="#top" class="flex items-center gap-2.5 rounded-xl pr-2 {FOCUS}"><span class="grid size-9 place-items-center rounded-xl bg-primary text-sm font-semibold text-white">HA</span><span class="text-sm font-semibold text-ink">{NAME}</span></a>
<ul id="desktop-menu" class="relative hidden items-center gap-1 lg:flex"><li id="nav-pill" class="nav-pill" aria-hidden="true"></li>{desktop}</ul>
<div class="flex items-center gap-2">
<a href="#contact" data-link="contact" class="contact-link hidden h-10 items-center gap-2 rounded-xl bg-primary px-4 text-sm font-semibold text-white transition hover:bg-primary-dark sm:inline-flex {FOCUS}">{icon("mail", "size-4")}Contact</a>
<button id="menu-button" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Open menu" class="grid size-10 place-items-center rounded-xl border border-line text-ink lg:hidden {FOCUS}">{icon("menu", "menu-open size-5")}{icon("x", "menu-close size-5")}</button>
</div>
<span class="pointer-events-none absolute inset-x-4 bottom-0 h-0.5 overflow-hidden rounded-full"><span id="progress" class="progress block h-full bg-primary"></span></span>
</nav>
<div id="mobile-menu" class="mx-auto mt-2 max-w-5xl rounded-2xl border border-line bg-white p-2 shadow-lift lg:hidden">
<ul>{phone}<li class="sm:hidden"><a href="#contact" data-link="contact" class="nav-link flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium hover:bg-band {FOCUS}">{icon("mail", "size-4")}Contact</a></li></ul>
</div>
</header>"""


# Photo with turning rings
def portrait():
    return f"""<div class="portrait enter" style="--delay:80ms">
<div class="float">
<svg viewBox="0 0 300 300" class="orbit" aria-hidden="true">
<circle class="spin-back" cx="150" cy="150" r="146" fill="none" stroke="{C['edge']}" stroke-width="1.6" stroke-dasharray="3 9"/>
<circle cx="150" cy="150" r="128" fill="none" stroke="{C['tint']}" stroke-width="6"/>
<g class="spin"><circle class="arc" cx="150" cy="150" r="128" fill="none" stroke="{C['primary']}" stroke-width="6" stroke-linecap="round" pathLength="100" stroke-dasharray="26 24 12 38"/></g>
<g class="spin-slow"><circle cx="150" cy="4" r="5.5" fill="{C['primary']}"/><circle cx="276.4" cy="223" r="3.5" fill="{C['edge']}"/></g>
</svg>
<img src="{PHOTO}" width="460" height="460" alt="Portrait of {NAME}" fetchpriority="high" class="photo">
</div>
</div>"""


# Introduction
def intro():
    return f"""<!-- Introduction -->
<section id="top" class="relative overflow-hidden pt-22 pb-10 sm:pt-28 sm:pb-14">
<div class="dotgrid" aria-hidden="true"></div>
<div class="{WRAP} relative grid items-center gap-4 lg:grid-cols-[1.35fr_1fr] lg:gap-10">
<div class="order-2 text-center lg:order-1 lg:text-left">
<p class="enter inline-flex items-center gap-2.5 rounded-full border border-line bg-white px-3.5 py-1.5 text-xs font-medium text-ink shadow-soft sm:text-sm"><span class="status-dot" aria-hidden="true"></span>{data.OPEN_TO}</p>
<h1 class="enter mt-4 text-4xl font-semibold tracking-tight text-ink sm:text-6xl" style="--delay:80ms">{NAME}</h1>
<p class="enter mt-2 text-xl font-medium leading-snug text-primary-dark sm:text-3xl" style="--delay:160ms">Machine learning and <span class="whitespace-nowrap">software engineering</span></p>
<p class="enter mx-auto mt-3 max-w-xl sm:text-lg lg:mx-0" style="--delay:240ms">{data.SUMMARY}</p>
<p class="enter mt-3 flex items-center justify-center gap-2 text-sm lg:justify-start" style="--delay:300ms">{icon("map-pin", "size-4 shrink-0 text-primary")}{data.LOCATION}</p>
<div class="enter mt-5 flex flex-wrap justify-center gap-2 sm:gap-3 lg:justify-start" style="--delay:360ms">
<a href="#projects" class="group {BUTTON}">View projects{icon("arrow-down", "size-4 transition group-hover:translate-y-0.5")}</a>
<a href="#experience" class="{BUTTON_PLAIN}">{icon("briefcase", "size-4")}My experience</a>
</div>
</div>
<div class="order-1 flex flex-col items-center lg:order-2">
{portrait()}
<button id="motion-button" type="button" aria-pressed="false" class="mt-2 inline-flex h-9 items-center gap-2 rounded-full border border-line bg-white px-3.5 text-xs font-medium text-ink transition hover:border-primary {FOCUS}">{icon("pause", "pause-icon size-3.5")}{icon("play", "play-icon size-3.5")}<span id="motion-label">Pause motion</span></button>
</div>
</div>
</section>"""


# Section with an indigo title pill between two lines
def section(slug, key, title, body, count=0, band=False):
    chip = f'<span class="rounded-full bg-white/20 px-2.5 py-0.5 text-xs">{count}</span>' if count else ""
    return f"""<!-- {title} -->
<section id="{slug}" aria-labelledby="{slug}-title" class="scroll-mt-20 border-t border-line py-10 sm:py-14{' bg-band' if band else ''}">
<div class="{WRAP}">
<div class="reveal mb-7 flex items-center gap-4"><span class="rule rule-left" aria-hidden="true"></span>
<h2 id="{slug}-title" class="inline-flex h-11 shrink-0 items-center gap-2.5 rounded-full bg-primary pl-5 font-semibold text-white {'pr-2.5' if count else 'pr-5'}">{icon(key, "size-4.5")}{title}{chip}</h2>
<span class="rule rule-right" aria-hidden="true"></span></div>
{body}
</div>
</section>"""


def about():
    cards = "".join(f"""<li class="reveal" style="--delay:{i * 110}ms">
<div class="flex h-full items-start gap-3 {CARD} p-4 md:flex-col md:items-center md:p-5 md:text-center {LIFT}">
<span class="{TILE}">{icon(key, "size-5")}</span>
<div><h3 class="font-semibold text-ink">{title}</h3>
<p class="mt-1 text-sm">{text}</p></div>
</div>
</li>""" for i, (key, title, text) in enumerate(SERVICES))
    return (f'<p class="reveal mx-auto mb-6 max-w-3xl text-center sm:text-lg">{ABOUT}</p>'
            f'<ul class="grid gap-4 md:grid-cols-3" aria-label="What I do">{cards}</ul>')


def skills():
    cards = []
    for n, (_, title, items) in enumerate(data.STACK):
        tiles = "".join(
            f'<li class="w-[calc(25%-0.375rem)] sm:w-[calc(25%-0.5625rem)]"><div class="tile flex h-full flex-col items-center justify-center gap-2 rounded-xl border '
            f'border-line bg-white px-1 py-3 sm:py-4 {LIFT}">'
            f'{icon(key, "logo h-8 w-12 sm:h-10 sm:w-14", fit=True)}'
            f'<span class="text-center text-[11px] leading-tight text-ink sm:text-[13px]">{esc(label)}</span></div></li>'
            for key, label in items)
        cards.append(
            f'<div class="reveal overflow-hidden {CARD}" style="--delay:{(n % 2) * 120}ms">'
            f'<h3 class="flex items-center justify-between bg-tint px-4 py-3 font-semibold text-primary-dark sm:px-5">'
            f'{title}<span class="rounded-full bg-white px-2.5 py-0.5 text-xs">{len(items)}</span></h3>'
            f'<ul class="flex flex-wrap justify-center gap-2 p-3 sm:gap-3 sm:p-5">{tiles}</ul></div>')
    return f'<div class="grid gap-4 md:grid-cols-2">{"".join(cards)}</div>'


# Timeline with a line that fills while scrolling
def experience():
    items = []
    for role, company, dates, key, duties in EXPERIENCE:
        chip = ""
        if dates:
            look = "bg-primary text-white" if dates.endswith("present") else "bg-tint text-primary-dark"
            chip = (f'<p class="inline-flex shrink-0 items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium {look}">'
                    f'{icon("calendar", "size-3.5")}{dates}</p>')
        points = "".join(f"<li>{esc(duty)}</li>" for duty in duties)
        points = f'<ul class="mt-3 grid list-disc gap-1.5 pl-4 text-sm marker:text-primary">{points}</ul>' if duties else ""
        items.append(f"""<li class="reveal relative pl-14 sm:pl-16">
<span class="absolute top-4 left-0 z-10 grid size-10 place-items-center rounded-full border-2 border-primary bg-white text-primary-dark sm:left-1">{icon(key, "size-4.5")}</span>
<div class="{CARD} p-4 sm:p-5 {LIFT}">
<div class="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
<div><h3 class="font-semibold text-ink">{role}</h3><p class="text-sm font-medium text-primary-dark">{company}</p></div>
{chip}
</div>
{points}
</div>
</li>""")
    return (f'<div id="timeline" class="relative mx-auto max-w-3xl">'
            f'<span class="timeline-track" aria-hidden="true"></span><span id="timeline-fill" class="timeline-fill" aria-hidden="true"></span>'
            f'<ol class="grid gap-4">{"".join(items)}</ol></div>')


def project_card(p, wide, order):
    chips = "".join(
        f'<li class="flex items-center gap-1.5">'
        f'{icon(key, "size-3.5 shrink-0" + (" text-primary" if key.startswith("lu:") else ""))}{esc(label)}</li>'
        for key, label in p["tech"])
    steps = "".join(f'<li style="--step:{i}"><span class="step">{esc(step)}</span></li>' for i, step in enumerate(p["flow"]))
    badge = (f'<span class="basis-full sm:basis-auto"><span class="inline-block rounded-full border border-edge bg-tint px-3 py-1 '
             f'text-xs font-semibold text-primary-dark">{p["badge"]}</span></span>') if p.get("badge") else ""
    return f"""<li class="reveal{' lg:col-span-2' if wide else ''}" style="--delay:{(order % 2) * 110}ms">
<a href="{data.GITHUB}/{p['repo']}" class="project group flex h-full flex-col {CARD} p-4 sm:p-5 {LIFT} {FOCUS}">
<span class="flex flex-wrap items-center gap-3">
<span class="{TILE} transition duration-300 group-hover:scale-110">{icon(p["icon"], "size-5")}</span>
<h3 class="min-w-0 flex-1 text-lg font-semibold leading-snug text-ink">{esc(p["title"])}</h3>
{badge}
</span>
<span class="mt-3 block text-sm">{esc(p["text"])}</span>
<ol class="flow mt-4 mb-4" aria-label="How it works">{steps}</ol>
<span class="mt-auto flex flex-wrap items-center justify-between gap-3 border-t border-line pt-3">
<ul aria-label="Built with" class="flex flex-wrap gap-x-4 gap-y-1.5 text-xs text-ink">{chips}</ul>
<span class="ml-auto inline-flex h-9 items-center gap-1.5 rounded-full bg-primary px-4 text-xs font-semibold text-white transition group-hover:bg-primary-dark">View code{icon("arrow-up-right", "size-3.5 transition group-hover:translate-x-0.5 group-hover:-translate-y-0.5")}</span>
</span>
</a>
</li>"""


def projects():
    cards = "".join(project_card(p, i == 0, i + 1) for i, p in enumerate(data.PROJECTS))
    return (f'<ul class="grid gap-4 lg:grid-cols-2">{cards}</ul>'
            f'<p class="reveal mt-7 text-center"><a href="{data.ALL_PROJECTS}" class="group {BUTTON}">'
            f'{icon("si:github", "github-mark size-5")}All projects on GitHub'
            f'{icon("arrow-up-right", "size-4 transition group-hover:translate-x-0.5 group-hover:-translate-y-0.5")}</a></p>')


def education():
    courses = "".join(f'<li class="rounded-full border border-line bg-band px-3 py-1 text-xs text-ink">{c}</li>' for c in COURSES)
    certificates = "".join(f"""<li class="flex items-center gap-3 border-t border-line py-3 first:border-t-0 first:pt-0 last:pb-0">
<span class="{TILE}">{icon("award", "size-5")}</span>
<span><span class="block text-sm font-semibold text-ink">{name}</span><span class="block text-xs">{issuer}, {year}</span></span>
</li>""" for name, issuer, year in CERTIFICATES)
    return f"""<div class="grid gap-4 lg:grid-cols-2">
<div class="reveal {CARD} p-5 {LIFT}">
<div class="flex items-center gap-3"><span class="{TILE}">{icon("graduation-cap", "size-5")}</span>
<div><h3 class="font-semibold text-ink">{DEGREE[0]}</h3><p class="text-sm font-medium text-primary-dark">{DEGREE[1]}</p></div></div>
<h4 class="mt-5 mb-2.5 flex items-center gap-2 text-sm font-semibold text-ink">{icon("book-open", "size-4 text-primary")}Coursework</h4>
<ul class="flex flex-wrap gap-2">{courses}</ul>
</div>
<div class="reveal {CARD} p-5 {LIFT}" style="--delay:120ms">
<h3 class="mb-4 font-semibold text-ink">Certificates</h3>
<ul>{certificates}</ul>
</div>
</div>"""


def contact():
    cards = []
    for i, (key, title, text, href) in enumerate(CONTACTS):
        copy = ""
        if title == "Email":
            copy = (f'<button type="button" id="copy-email" data-email="{esc(text)}" aria-label="Copy email address" '
                    f'class="grid size-10 shrink-0 place-items-center rounded-xl border border-line text-ink transition '
                    f'hover:border-primary hover:text-primary-dark {FOCUS}">{icon("copy", "copy-icon size-4")}'
                    f'{icon("check", "done-icon size-4")}</button>')
        cards.append(f"""<li class="reveal" style="--delay:{i * 110}ms">
<div class="flex h-full items-center gap-2 {CARD} p-3 {LIFT}">
<a href="{esc(href)}" class="flex min-w-0 flex-1 items-center gap-3 rounded-xl {FOCUS}">
<span class="{TILE}">{icon(key, "size-5")}</span>
<span class="min-w-0"><span class="block font-semibold text-ink">{title}</span><span class="block text-xs break-all">{esc(text)}</span></span>
</a>
{copy}
</div>
</li>""")
    return (f'<ul class="grid gap-3 lg:grid-cols-3">{"".join(cards)}</ul>'
            f'<p id="copy-status" role="status" class="mt-2 min-h-5 text-center text-sm"></p>')


def footer():
    return f"""<!-- Footer -->
<footer class="border-t border-line bg-band">
<p class="{WRAP} py-5 text-center text-sm">&copy; 2026 {NAME}</p>
</footer>
<a id="to-top" href="#top" aria-label="Back to top" class="to-top fixed right-4 bottom-4 z-20 grid size-12 place-items-center rounded-full bg-primary text-white shadow-lift {FOCUS}">{icon("arrow-up", "size-5")}</a>"""


def page_body():
    tools = sum(len(items) for *_, items in data.STACK)
    return "\n".join([
        '<a href="#main" class="sr-only focus:not-sr-only focus:fixed focus:top-20 focus:left-4 focus:z-40 focus:rounded-xl focus:bg-white focus:px-4 focus:py-2 focus:shadow-lift">Skip to content</a>',
        header(), '<main id="main">', intro(),
        section("about", "user-round", "About", about(), band=True),
        section("skills", "layers", "Skills", skills(), count=tools),
        section("experience", "briefcase", "Experience", experience(), count=len(EXPERIENCE), band=True),
        section("projects", "folder-git-2", "Featured projects", projects(), count=len(data.PROJECTS)),
        section("education", "graduation-cap", "Education", education(), band=True),
        section("contact", "mail", "Contact", contact()),
        "</main>", footer()])


# Custom styles and animations
def custom_css():
    return f""":root {{ color-scheme: light; --primary:{C['primary']}; --tint:{C['tint']}; --edge:{C['edge']}; --line:{C['line']}; }}
html {{ scroll-behavior: smooth; }}
.progress {{ transform: scaleX(0); transform-origin: left; }}
.js #mobile-menu {{ display: none; }}
.js #mobile-menu.open {{ display: block; }}
@media (min-width: 64rem) {{ .js #mobile-menu.open {{ display: none; }} }}
.nav-link[aria-current="true"] {{ color: {C['dark']}; }}
#mobile-menu .nav-link[aria-current="true"] {{ background: var(--tint); }}
.nav-pill {{ position: absolute; top: 0; bottom: 0; left: 0; width: 0; border-radius: .75rem; background: var(--tint);
  opacity: 0; transition: transform .35s cubic-bezier(.2,.7,.2,1), width .35s cubic-bezier(.2,.7,.2,1), opacity .2s; }}
.menu-close, #menu-button[aria-expanded="true"] .menu-open, .done-icon, .copied .copy-icon, .play-icon {{ display: none; }}
#menu-button[aria-expanded="true"] .menu-close, .copied .done-icon, .paused .play-icon {{ display: block; }}
.paused .pause-icon {{ display: none; }}
.github-mark {{ color: #fff !important; }}
.dotgrid {{ position: absolute; inset: 0; background-image: radial-gradient(var(--edge) 1.2px, transparent 1.4px);
  background-size: 22px 22px; mask-image: radial-gradient(60% 75% at 72% 42%, #000, transparent); }}
.portrait {{ width: 12rem; height: 12rem; }}
@media (min-width: 40rem) {{ .portrait {{ width: 15rem; height: 15rem; }} }}
@media (min-width: 64rem) {{ .portrait {{ width: 18.75rem; height: 18.75rem; }} }}
.float {{ position: relative; width: 100%; height: 100%; animation: float 7s ease-in-out infinite; }}
.orbit {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }}
.spin, .spin-back, .spin-slow {{ transform-box: view-box; transform-origin: center; }}
.spin {{ animation: spin 11s linear infinite; }}
.spin-back {{ animation: spin 48s linear infinite reverse; }}
.spin-slow {{ animation: spin 18s linear infinite; }}
.arc {{ animation: arc 1.4s cubic-bezier(.2,.7,.2,1) .3s both; }}
.photo {{ position: absolute; inset: 11.5%; width: 77%; height: 77%; border-radius: 9999px; object-fit: cover;
  background: #fff; box-shadow: 0 0 0 1px var(--line), 0 14px 32px rgb(15 23 42 / .14); transition: transform .4s ease; }}
.portrait:hover .photo {{ transform: scale(1.035); }}
.status-dot {{ width: .55rem; height: .55rem; flex: none; border-radius: 9999px; background: var(--primary);
  animation: ping 1.4s ease-out 3; }}
.rule {{ height: 1px; flex: 1; background: var(--edge); transition: transform .9s cubic-bezier(.2,.7,.2,1) .2s; }}
.rule-left {{ transform-origin: right; }}
.rule-right {{ transform-origin: left; }}
.js .reveal:not(.shown) .rule {{ transform: scaleX(0); }}
.tile .logo {{ transition: transform .3s ease; }}
.tile:hover .logo {{ transform: scale(1.14); }}
.timeline-track, .timeline-fill {{ position: absolute; top: 1.5rem; bottom: 1.5rem; left: calc(1.25rem - 1px); width: 2px; }}
@media (min-width: 40rem) {{ .timeline-track, .timeline-fill {{ left: calc(1.5rem - 1px); }} }}
.timeline-track {{ background: var(--line); }}
.timeline-fill {{ background: var(--primary); transform-origin: top; }}
.js .timeline-fill {{ transform: scaleY(0); }}
.flow {{ display: flex; flex-direction: column; }}
.flow li {{ position: relative; display: flex; flex: 1; min-width: 0; }}
.flow li + li {{ padding-top: .75rem; }}
.flow li + li::before {{ content: ""; position: absolute; top: 0; left: 50%; width: 2px; height: .75rem; margin-left: -1px; background: var(--edge); }}
.flow li + li::after {{ content: ""; position: absolute; top: 0; left: 50%; width: .5rem; height: .5rem; margin-left: -.25rem;
  border-radius: 9999px; background: var(--primary); opacity: 0; }}
.step {{ display: grid; flex: 1; min-height: 2rem; place-items: center; border: 1.5px solid var(--edge); border-radius: .75rem;
  background: var(--tint); padding: .35rem .6rem; text-align: center; font-size: .75rem; line-height: 1.25; font-weight: 500; color: {C['ink']}; }}
.flow.play .step {{ animation: lit 1.5s ease calc(var(--step) * 1.2s + .2s); }}
.flow.play li + li::after {{ animation: drop .6s ease-in-out calc(var(--step) * 1.2s - .4s); }}
@media (min-width: 40rem) {{
  .flow {{ flex-direction: row; align-items: stretch; }}
  .flow li + li {{ padding-top: 0; padding-left: 2rem; }}
  .step {{ min-height: 2.5rem; }}
  .flow li + li::before {{ top: 50%; left: 0; width: 2rem; height: 2px; margin: -1px 0 0; }}
  .flow li + li::after {{ top: 50%; left: 0; margin: -.25rem 0 0; }}
  .flow.play li + li::after {{ animation-name: slide; }}
}}
.to-top {{ opacity: 0; visibility: hidden; transform: translateY(12px); transition: opacity .25s, transform .25s, visibility .25s; }}
.to-top.show {{ opacity: 1; visibility: visible; transform: none; }}
.enter {{ animation: enter .7s cubic-bezier(.2,.7,.2,1) both; animation-delay: var(--delay, 0ms); }}
.js .reveal {{ opacity: 0; transform: translateY(18px); }}
.js .reveal.shown {{ opacity: 1; transform: none;
  transition: opacity .55s ease var(--delay, 0ms), transform .55s cubic-bezier(.2,.7,.2,1) var(--delay, 0ms); }}
.paused .float, .paused .spin, .paused .spin-back, .paused .spin-slow, .paused .flow *, .paused .flow *::after {{ animation-play-state: paused !important; }}
@keyframes enter {{ from {{ opacity: 0; transform: translateY(16px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
@keyframes float {{ 50% {{ transform: translateY(-7px); }} }}
@keyframes arc {{ from {{ stroke-dasharray: 0 50 0 50; }} to {{ stroke-dasharray: 26 24 12 38; }} }}
@keyframes ping {{ 0% {{ box-shadow: 0 0 0 0 rgb(79 70 229 / .45); }} 100% {{ box-shadow: 0 0 0 .55rem rgb(79 70 229 / 0); }} }}
@keyframes lit {{ 35%, 65% {{ border-color: var(--primary); background: #fff; transform: translateY(-3px); }} }}
@keyframes slide {{ 0% {{ left: 0; opacity: 0; }} 20%, 80% {{ opacity: 1; }} 100% {{ left: calc(2rem - .5rem); opacity: 0; }} }}
@keyframes drop {{ 0% {{ top: 0; opacity: 0; }} 20%, 80% {{ opacity: 1; }} 100% {{ top: calc(.75rem - .5rem); opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{
  html {{ scroll-behavior: auto; }}
  *, *::before, *::after {{ animation: none !important; transition: none !important; }}
  .js .reveal {{ opacity: 1; transform: none; }}
  .js .reveal:not(.shown) .rule, .js .timeline-fill {{ transform: none !important; }}
  #motion-button {{ display: none; }}
}}
@media print {{ .js .reveal {{ opacity: 1; transform: none; }} .js .timeline-fill {{ transform: none !important; }} }}"""


# Page behaviour
SCRIPT = """
// Mobile menu
const menuButton = document.getElementById('menu-button');
const mobileMenu = document.getElementById('mobile-menu');
const isOpen = () => mobileMenu.classList.contains('open');
function setMenu(open) {
  mobileMenu.classList.toggle('open', open);
  menuButton.setAttribute('aria-expanded', open);
  menuButton.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
}
menuButton.addEventListener('click', () => setMenu(!isOpen()));
mobileMenu.addEventListener('click', (e) => { if (e.target.closest('a')) setMenu(false); });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && isOpen()) { setMenu(false); menuButton.focus(); }
});

// Active section, progress bar, timeline and back-to-top button
const links = [...document.querySelectorAll('[data-link]')];
const pill = document.getElementById('nav-pill');
const progress = document.getElementById('progress');
const toTop = document.getElementById('to-top');
const timeline = document.getElementById('timeline');
const timelineFill = document.getElementById('timeline-fill');
const sections = SECTION_IDS.map((id) => document.getElementById(id));
// Remember the clicked section, because short sections share the end of the page
let chosen = '';
links.forEach((a) => a.addEventListener('click', () => { chosen = a.dataset.link; setTimeout(onScroll, 50); }));
['wheel', 'touchstart', 'keydown'].forEach((type) => addEventListener(type, () => { chosen = ''; }, { passive: true }));
function onScroll() {
  const max = document.documentElement.scrollHeight - innerHeight;
  progress.style.transform = `scaleX(${max > 0 ? Math.min(scrollY / max, 1) : 0})`;
  toTop.classList.toggle('show', scrollY > 600);
  const box = timeline.getBoundingClientRect();
  timelineFill.style.transform = `scaleY(${Math.min(Math.max((innerHeight * 0.75 - box.top) / box.height, 0), 1)})`;
  let current = '';
  for (const s of sections) if (s.getBoundingClientRect().top <= 160) current = s.id;
  if (max - scrollY < 4) current = chosen || 'contact';
  links.forEach((a) => a.setAttribute('aria-current', a.dataset.link === current));
  const active = document.querySelector(`#desktop-menu [data-link="${current}"]`);
  pill.style.opacity = active ? 1 : 0;
  if (active) {
    pill.style.width = `${active.offsetWidth}px`;
    pill.style.transform = `translateX(${active.offsetLeft}px)`;
  }
}
addEventListener('scroll', onScroll, { passive: true });
addEventListener('resize', onScroll);
document.fonts.ready.then(onScroll);

// Reveal on scroll
function watch(selector, threshold, action) {
  const items = document.querySelectorAll(selector);
  if (!('IntersectionObserver' in window)) { items.forEach(action); return; }
  const watcher = new IntersectionObserver((entries) => entries.forEach((entry) => {
    if (entry.isIntersecting) { action(entry.target); watcher.unobserve(entry.target); }
  }), { threshold });
  items.forEach((el) => watcher.observe(el));
}
watch('.reveal', 0.05, (el) => el.classList.add('shown'));

// Project steps: play when visible, replay on hover or keyboard focus
const play = (flow) => { flow.classList.remove('play'); void flow.offsetWidth; flow.classList.add('play'); };
watch('.flow', 0.9, play);
document.querySelectorAll('.project').forEach((card) => {
  ['mouseenter', 'focus'].forEach((type) => card.addEventListener(type, () => play(card.querySelector('.flow'))));
});

// Pause or play motion
const motionButton = document.getElementById('motion-button');
motionButton.addEventListener('click', () => {
  const paused = document.documentElement.classList.toggle('paused');
  motionButton.setAttribute('aria-pressed', paused);
  document.getElementById('motion-label').textContent = paused ? 'Play motion' : 'Pause motion';
});

// Copy email address
const copyButton = document.getElementById('copy-email');
const copyStatus = document.getElementById('copy-status');
copyButton.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(copyButton.dataset.email);
    copyButton.classList.add('copied');
    copyStatus.textContent = 'Email address copied';
  } catch {
    copyStatus.textContent = 'Copying failed. Select the address instead.';
  }
  setTimeout(() => { copyButton.classList.remove('copied'); copyStatus.textContent = ''; }, 2500);
});
"""


# Compile the Tailwind classes used on the page
def stylesheet(body):
    (WEB / "page.html").write_text(body, encoding="utf-8")
    (WEB / "input.css").write_text(f"""@import "tailwindcss" source(none);
@source "./page.html";
@theme inline {{
  --color-band: {C['band']};
  --color-line: {C['line']};
  --color-ink: {C['ink']};
  --color-text: {C['body']};
  --color-primary: {C['primary']};
  --color-primary-dark: {C['dark']};
  --color-tint: {C['tint']};
  --color-edge: {C['edge']};
  --shadow-soft: 0 1px 2px rgb(15 23 42 / .05), 0 4px 14px rgb(15 23 42 / .04);
  --shadow-lift: 0 2px 6px rgb(15 23 42 / .06), 0 14px 32px rgb(15 23 42 / .10);
  --font-sans: "IBM Plex Sans", ui-sans-serif, system-ui, sans-serif;
}}
{custom_css()}
""", encoding="utf-8")
    cli = WEB / "node_modules" / "@tailwindcss" / "cli" / "dist" / "index.mjs"
    subprocess.run(["node", str(cli), "-i", "input.css", "-o", "output.css", "--minify"], cwd=WEB, check=True,
                   capture_output=True)
    return (WEB / "output.css").read_text(encoding="utf-8").strip()


# Stop the build if any text colour is hard to read
def check_colours():
    pairs = [("body", "page"), ("body", "band"), ("body", "tint"), ("ink", "tint"), ("dark", "tint"),
             ("dark", "page"), ("page", "primary")]
    for fore, back in pairs:
        if data.contrast(C[fore], C[back]) < 4.5:
            raise SystemExit(f"{fore} on {back} is below 4.5:1")


def main():
    check_colours()
    if not (OUT.parent / PHOTO).exists():
        raise SystemExit(f"photo is missing: {OUT.parent / PHOTO}")
    body = page_body()
    ids = [slug for slug, *_ in MENU] + ["contact"]
    script = SCRIPT.replace("SECTION_IDS", str(ids))
    favicon = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
               "%3Crect width='32' height='32' rx='9' fill='%234f46e5'/%3E%3Ctext x='16' y='21.5' "
               "font-family='Arial' font-size='14' font-weight='700' text-anchor='middle' fill='%23fff'%3EHA"
               "%3C/text%3E%3C/svg%3E")
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{C['page']}">
<title>{NAME} | {data.ROLE}</title>
<meta name="description" content="{esc(DESCRIPTION)}">
<meta property="og:title" content="{NAME}">
<meta property="og:description" content="{esc(DESCRIPTION)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{data.SITE}/">
<meta property="og:image" content="{data.SITE}/{PHOTO}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="{favicon}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
/* Styles (built with Tailwind CSS) */
{stylesheet(body)}
</style>
<script>document.documentElement.classList.add('js');</script>
<noscript><style>header{{position:static}}#top{{padding-top:1.5rem}}#menu-button,#motion-button{{display:none}}.float,.spin,.spin-back,.spin-slow{{animation:none}}</style></noscript>
</head>
<body class="bg-white font-sans leading-relaxed text-text antialiased">
{body}
<script>{script}</script>
</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"{OUT.name}: {len(page) // 1024} KB, {len(data.PROJECTS)} projects, {len(EXPERIENCE)} roles")


if __name__ == "__main__":
    main()
