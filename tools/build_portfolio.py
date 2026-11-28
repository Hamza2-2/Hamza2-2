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

# Section accent colours (text, soft background)
ACCENTS = dict(data.ACCENTS, rose=("#a3235a", "#fdeef4"))

# Introduction
NAME = "Hamza Afzal"
SUMMARY = "I build machine learning models and the applications that put them to use."
STUDY = "BS Computer Science, Bahria University Islamabad"
DESCRIPTION = f"{NAME}. {data.ROLE}. {data.OPEN_TO}. {data.LOCATION}."

# Hero steps: icon, title, text, accent
STEPS = [
    ("database", "Data", "Collecting, cleaning and features", "teal"),
    ("brain-circuit", "Models", "Training and evaluation", "indigo"),
    ("app-window", "Apps", "APIs, web and mobile interfaces", "amber"),
]

# Contact cards: icon, title, text, link
CONTACTS = [
    ("si:gmail", "Email", data.EMAIL, f"mailto:{data.EMAIL}"),
    ("si:linkedin", "LinkedIn", "in/hamza-afzal-754856253", "https://www.linkedin.com/in/hamza-afzal-754856253/"),
    ("si:github", "GitHub", "Hamza2-2", data.GITHUB),
]

# Experience: role, company, dates, work
EXPERIENCE = [
    ("Software Development Intern", "Ninjas Code Pvt Ltd", "Feb 2025 to Apr 2025",
     "Worked on repository analytics and workflow, and handled issues and feature requests "
     "across active projects."),
    ("Software Development Intern", "HighMark Technologies", "Jul 2024 to Aug 2024",
     "Built internal business tools with Windows Forms and tuned SQL Server queries for reporting."),
]

# Menu: section id, label, icon
MENU = [("stack", "Tech stack", "layers"), ("projects", "Projects", "folder-git-2"),
        ("experience", "Experience", "briefcase")]

# Shared classes
WRAP = "mx-auto w-full max-w-5xl px-4 sm:px-6"
FOCUS = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
CARD = "rounded-2xl border border-line bg-card shadow-soft"
LIFT = "transition duration-300 hover:-translate-y-1 hover:border-(--fg) hover:shadow-lift"


def esc(text):
    return html.escape(text, quote=True)


def accent(name):
    fg, tint = ACCENTS[name]
    return f"--fg:{fg};--tint:{tint}"


# Brand and line icons as inline SVG
def icon(key, classes, fit=False):
    kind, name = key.split(":")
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


def header():
    desktop = "".join(
        f'<li><a href="#{slug}" data-link="{slug}" class="nav-link relative z-10 flex items-center gap-2 rounded-xl '
        f'px-3.5 py-2 text-sm font-medium hover:text-ink {FOCUS}">{icon("lu:" + key, "size-4")}{label}</a></li>'
        for slug, label, key in MENU)
    phone = "".join(
        f'<li><a href="#{slug}" data-link="{slug}" class="nav-link flex items-center gap-3 rounded-xl px-3 py-3 '
        f'text-sm font-medium hover:bg-page {FOCUS}">{icon("lu:" + key, "size-4")}{label}</a></li>'
        for slug, label, key in MENU)
    return f"""<!-- Navigation bar -->
<header class="fixed inset-x-0 top-0 z-30 px-3 pt-3">
<nav aria-label="Main" class="relative mx-auto flex h-14 max-w-5xl items-center justify-between gap-2 rounded-2xl border border-line bg-white/90 px-2 shadow-lift backdrop-blur-md sm:px-2.5">
<a href="#top" class="flex items-center gap-2.5 rounded-xl pr-2 {FOCUS}"><span class="monogram grid size-9 place-items-center rounded-xl text-sm font-semibold text-white">HA</span><span class="text-sm font-semibold text-ink">{NAME}</span></a>
<ul id="desktop-menu" class="relative hidden items-center gap-1 md:flex"><li id="nav-pill" class="nav-pill" aria-hidden="true"></li>{desktop}</ul>
<div class="flex items-center gap-2">
<a href="#contact" data-link="contact" class="hidden h-10 items-center gap-2 rounded-xl bg-primary px-4 text-sm font-semibold text-white transition hover:bg-primary-dark sm:inline-flex {FOCUS}">{icon("lu:mail", "size-4")}Contact</a>
<button id="menu-button" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Open menu" class="grid size-10 place-items-center rounded-xl border border-line text-ink md:hidden {FOCUS}">{icon("lu:menu", "menu-open size-5")}{icon("lu:x", "menu-close size-5")}</button>
</div>
<span class="pointer-events-none absolute inset-x-4 bottom-0 h-0.5 overflow-hidden rounded-full"><span id="progress" class="progress block h-full"></span></span>
</nav>
<div id="mobile-menu" class="mx-auto mt-2 max-w-5xl rounded-2xl border border-line bg-white p-2 shadow-lift md:hidden">
<ul>{phone}<li class="sm:hidden"><a href="#contact" data-link="contact" class="nav-link flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium hover:bg-page {FOCUS}">{icon("lu:mail", "size-4")}Contact</a></li></ul>
</div>
</header>"""


def intro():
    facts = "".join(
        f'<li class="flex items-center gap-2">{icon(key, "size-4 shrink-0 text-primary")}<span>{esc(text)}</span></li>'
        for key, text in [("lu:map-pin", data.LOCATION), ("lu:graduation-cap", STUDY)])
    steps = ""
    for i, (key, title, text, tone) in enumerate(STEPS):
        link = '<span class="connector" aria-hidden="true"></span>' if i else ""
        steps += (f'<li class="enter relative" style="{accent(tone)};--delay:{350 + i * 180}ms">{link}'
                  f'<div class="flex items-center gap-4 {CARD} p-4 {LIFT}">'
                  f'<span class="grid size-12 shrink-0 place-items-center rounded-2xl bg-(--tint) text-(--fg)">'
                  f'{icon("lu:" + key, "size-6")}</span><span><span class="block font-semibold text-ink">{title}</span>'
                  f'<span class="block text-sm">{text}</span></span></div></li>')
    return f"""<!-- Introduction -->
<section id="top" class="relative overflow-hidden pt-28 pb-8 sm:pt-32 sm:pb-12">
<div class="glow" aria-hidden="true"><div class="blob blob-a"></div><div class="blob blob-b"></div><div class="blob blob-c"></div></div>
<div class="{WRAP} relative grid items-center gap-10 lg:grid-cols-[1.25fr_1fr]">
<div>
<p class="enter inline-flex items-center gap-2.5 rounded-full border border-line bg-white px-3.5 py-1.5 text-sm font-medium text-ink shadow-soft"><span class="status-dot" aria-hidden="true"></span>{data.OPEN_TO}</p>
<h1 class="enter mt-5 text-5xl font-semibold tracking-tight text-ink sm:text-6xl" style="--delay:80ms">{NAME}</h1>
<p class="enter mt-3 text-2xl font-medium leading-snug text-ink sm:text-3xl" style="--delay:160ms"><span class="mark">Machine learning</span> and <span class="mark mark-teal whitespace-nowrap">software engineering</span></p>
<p class="enter mt-4 max-w-xl text-lg" style="--delay:240ms">{SUMMARY}</p>
<ul class="enter mt-4 grid gap-1.5 text-sm" style="--delay:300ms">{facts}</ul>
<a href="#projects" class="enter group mt-6 inline-flex h-12 items-center gap-2 rounded-xl bg-primary px-5 font-semibold text-white shadow-lift transition hover:bg-primary-dark {FOCUS}" style="--delay:360ms">View projects{icon("lu:arrow-down", "size-4 transition group-hover:translate-y-0.5")}</a>
</div>
<ol class="grid gap-6" aria-label="How I work: data, models, applications">{steps}</ol>
</div>
</section>"""


def banner(slug, key, title, note, tone):
    return f"""<div class="reveal relative overflow-hidden rounded-3xl bg-(--tint) p-5 sm:p-6" style="{accent(tone)}">
<span class="ring ring-a" aria-hidden="true"></span><span class="ring ring-b" aria-hidden="true"></span>
<div class="relative flex items-center gap-4">
<span class="grid size-12 shrink-0 place-items-center rounded-2xl bg-white text-(--fg) shadow-soft">{icon(key, "size-6")}</span>
<div><h2 id="{slug}-title" class="text-2xl font-semibold tracking-tight text-ink">{title}</h2><p class="text-sm">{note}</p></div>
</div>
</div>"""


def section(slug, key, title, note, tone, body):
    return f"""<!-- {title} -->
<section id="{slug}" aria-labelledby="{slug}-title" class="scroll-mt-20 py-5 sm:py-7">
<div class="{WRAP}">
{banner(slug, key, title, note, tone)}
<div class="mt-5">{body}</div>
</div>
</section>"""


def stack():
    cards = []
    for n, (_, title, tone, items) in enumerate(data.STACK):
        tiles = "".join(
            f'<li class="w-[calc(25%-0.375rem)] sm:w-[calc(25%-0.5625rem)]"><div class="tile flex h-full flex-col items-center justify-center gap-2 rounded-xl border '
            f'border-line bg-white px-1 py-3 sm:py-4 {LIFT}">'
            f'{icon(key, "logo h-8 w-12 sm:h-10 sm:w-14", fit=True)}'
            f'<span class="text-center text-[11px] leading-tight text-ink sm:text-[13px]">{esc(label)}</span></div></li>'
            for key, label in items)
        cards.append(
            f'<div class="reveal overflow-hidden {CARD}" style="{accent(tone)};--delay:{(n % 2) * 120}ms">'
            f'<h3 class="flex items-center justify-between bg-(--tint) px-4 py-3 font-semibold text-(--fg) sm:px-5">'
            f'{title}<span class="rounded-full bg-white px-2.5 py-0.5 text-xs">{len(items)}</span></h3>'
            f'<ul class="flex flex-wrap justify-center gap-2 p-3 sm:gap-3 sm:p-5">{tiles}</ul></div>')
    return f'<div class="grid gap-4 md:grid-cols-2">{"".join(cards)}</div>'


def project_card(p, span, tone, order):
    chips = "".join(
        f'<li class="flex items-center gap-1.5">'
        f'{icon(key, "size-3.5 shrink-0" + (" text-(--fg)" if key.startswith("lu:") else ""))}{esc(label)}</li>'
        for key, label in p["tech"])
    return f"""<li class="reveal {span}" style="{accent(tone)};--delay:{(order % 3) * 90}ms">
<a href="{data.GITHUB}/{p['repo']}" class="group relative flex h-full flex-col overflow-hidden {CARD} p-4 {LIFT} {FOCUS}">
<span class="accent-bar" aria-hidden="true"></span>
<span class="flex items-center gap-3">
<span class="grid size-11 shrink-0 place-items-center rounded-xl bg-(--tint) text-(--fg) transition duration-300 group-hover:scale-110">{icon("lu:" + p["icon"], "size-5")}</span>
<span class="flex-1 font-semibold leading-snug text-ink">{esc(p["title"])}</span>
{icon("lu:arrow-up-right", "size-4 shrink-0 self-start text-(--fg) transition duration-300 group-hover:translate-x-0.5 group-hover:-translate-y-0.5")}
</span>
<span class="mt-3 mb-3 block text-sm">{esc(p["text"])}</span>
<ul aria-label="Built with" class="mt-auto flex flex-wrap gap-x-4 gap-y-1.5 border-t border-line pt-3 text-xs text-ink">{chips}</ul>
</a>
</li>"""


def projects():
    wide = data.wide_cards()
    button = (f'<button type="button" data-filter="{{0}}" aria-pressed="{{3}}" class="filter inline-flex h-10 items-center '
              f'gap-2 rounded-full border border-line bg-white px-4 text-sm font-medium transition hover:border-primary {FOCUS}">'
              f'{{1}}<span class="filter-count rounded-full bg-page px-2 text-xs">{{2}}</span></button>')
    buttons = button.format("all", "All", len(data.PROJECTS), "true")
    groups = []
    for group, title, tone, _ in data.GROUPS:
        members = [p for p in data.PROJECTS if p["group"] == group]
        buttons += button.format(group, title, len(members), "false")
        cards = "".join(project_card(p, "lg:col-span-3" if p["slug"] in wide else "lg:col-span-2", tone, i)
                        for i, p in enumerate(members))
        groups.append(f'<div data-group="{group}" style="{accent(tone)}">'
                      f'<h3 class="mb-3 flex items-center gap-2.5 font-semibold text-ink">'
                      f'<span class="size-2.5 rounded-full bg-(--fg)" aria-hidden="true"></span>{title}</h3>'
                      f'<ul class="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">{cards}</ul></div>')
    return (f'<div role="group" aria-label="Filter projects" class="reveal mb-5 flex flex-wrap gap-2">{buttons}</div>'
            f'<div class="grid gap-7">{"".join(groups)}</div>')


def experience():
    cards = "".join(f"""<li class="reveal" style="{accent("rose")};--delay:{i * 140}ms">
<div class="flex h-full flex-col {CARD} p-5 {LIFT}">
<div class="flex items-center gap-3">
<span class="grid size-11 shrink-0 place-items-center rounded-xl bg-(--tint) text-(--fg)">{icon("lu:briefcase", "size-5")}</span>
<div><h3 class="font-semibold text-ink">{role}</h3><p class="text-sm font-medium text-(--fg)">{company}</p></div>
</div>
<p class="mt-3 mb-4 text-sm">{work}</p>
<p class="mt-auto inline-flex w-fit items-center gap-2 rounded-full bg-(--tint) px-3 py-1 text-xs font-medium text-(--fg)">{icon("lu:calendar", "size-3.5")}{dates}</p>
</div>
</li>""" for i, (role, company, dates, work) in enumerate(EXPERIENCE))
    return f'<ol class="grid gap-4 md:grid-cols-2">{cards}</ol>'


def contact():
    cards = []
    for i, (key, title, text, href) in enumerate(CONTACTS):
        copy = ""
        if title == "Email":
            copy = (f'<button type="button" id="copy-email" data-email="{esc(text)}" aria-label="Copy email address" '
                    f'class="grid size-10 shrink-0 place-items-center rounded-xl border border-line text-ink transition '
                    f'hover:border-(--fg) hover:text-(--fg) {FOCUS}">{icon("lu:copy", "copy-icon size-4")}'
                    f'{icon("lu:check", "done-icon size-4")}</button>')
        cards.append(f"""<li class="reveal" style="{accent("teal")};--delay:{i * 110}ms">
<div class="flex h-full items-center gap-2 {CARD} p-3 {LIFT}">
<a href="{esc(href)}" class="flex min-w-0 flex-1 items-center gap-3 rounded-xl {FOCUS}">
<span class="grid size-11 shrink-0 place-items-center rounded-xl bg-(--tint) text-(--fg)">{icon(key, "size-5")}</span>
<span class="min-w-0"><span class="block font-semibold text-ink">{title}</span><span class="block text-xs break-all">{esc(text)}</span></span>
</a>
{copy}
</div>
</li>""")
    return (f'<ul class="grid gap-3 md:grid-cols-3">{"".join(cards)}</ul>'
            f'<p id="copy-status" role="status" class="mt-2 min-h-5 text-sm"></p>')


def footer():
    return f"""<!-- Footer -->
<footer class="mt-4 border-t border-line bg-white">
<p class="{WRAP} py-5 text-center text-sm">&copy; 2026 {NAME}</p>
</footer>
<a id="to-top" href="#top" aria-label="Back to top" class="to-top fixed right-4 bottom-4 z-20 grid size-12 place-items-center rounded-full bg-primary text-white shadow-lift {FOCUS}">{icon("lu:arrow-up", "size-5")}</a>"""


def page_body():
    tools = sum(len(items) for *_, items in data.STACK)
    return "\n".join([
        f'<a href="#main" class="sr-only focus:not-sr-only focus:fixed focus:top-20 focus:left-4 focus:z-40 focus:rounded-xl focus:bg-white focus:px-4 focus:py-2 focus:shadow-lift">Skip to content</a>',
        header(), '<main id="main">', intro(),
        section("stack", "lu:layers", "Tech stack", f"{tools} languages and tools used in my projects", "violet", stack()),
        section("projects", "lu:folder-git-2", "Projects",
                f"{len(data.PROJECTS)} projects. Filter by area, then open any card for the code.", "indigo", projects()),
        section("experience", "lu:briefcase", "Experience", "Software development internships", "rose", experience()),
        section("contact", "lu:mail", "Contact", "Send an email, or find me on LinkedIn and GitHub", "teal", contact()),
        "</main>", footer()])


# Custom styles and short animations
def custom_css():
    c = data.C
    return f""":root {{ color-scheme: light; --page:{c['page']}; --card:{c['card']}; --line:{c['line']}; --ink:{c['ink']};
  --body:{c['body']}; --primary:{c['primary']}; --primary-dark:#4338ca; }}
html {{ scroll-behavior: smooth; }}
.monogram {{ background: linear-gradient(135deg, #4f46e5, #0f766e); }}
.progress {{ background: linear-gradient(90deg, #4f46e5, #0f766e); transform: scaleX(0); transform-origin: left; }}
.js #mobile-menu {{ display: none; }}
.js #mobile-menu.open {{ display: block; }}
@media (min-width: 48rem) {{ .js #mobile-menu.open {{ display: none; }} }}
.nav-link[aria-current="true"] {{ color: var(--primary); }}
#mobile-menu .nav-link[aria-current="true"] {{ background: #eef0ff; }}
.nav-pill {{ position: absolute; top: 0; bottom: 0; left: 0; width: 0; border-radius: .75rem; background: #eef0ff;
  opacity: 0; transition: transform .35s cubic-bezier(.2,.7,.2,1), width .35s cubic-bezier(.2,.7,.2,1), opacity .2s; }}
.menu-close, #menu-button[aria-expanded="true"] .menu-open, .done-icon, .copied .copy-icon {{ display: none; }}
#menu-button[aria-expanded="true"] .menu-close, .copied .done-icon {{ display: block; }}
.glow {{ position: absolute; inset: 0; mask-image: linear-gradient(#000 55%, transparent); }}
.blob {{ position: absolute; border-radius: 9999px; filter: blur(60px); animation: drift 4.5s cubic-bezier(.2,.7,.2,1) both; }}
.blob-a {{ width: 22rem; height: 22rem; top: -6rem; left: -6rem; background: #c7ccff; opacity: .6; }}
.blob-b {{ width: 20rem; height: 20rem; top: 2rem; right: -5rem; background: #b8ebe3; opacity: .55; animation-delay: .1s; }}
.blob-c {{ width: 14rem; height: 14rem; bottom: -5rem; left: 38%; background: #ffe0b8; opacity: .55; animation-delay: .2s; }}
.ring {{ position: absolute; border-radius: 9999px; border: 18px solid var(--fg); opacity: .07; }}
.ring-a {{ width: 9rem; height: 9rem; top: -3.5rem; right: -1.5rem; }}
.ring-b {{ width: 5rem; height: 5rem; bottom: -2.5rem; right: 7rem; }}
.mark {{ background: linear-gradient(#c7ccff, #c7ccff) left bottom / 100% .32em no-repeat;
  animation: draw 1.1s ease .6s both; }}
.mark-teal {{ background-image: linear-gradient(#a9e4da, #a9e4da); animation-delay: 1s; }}
.status-dot {{ width: .6rem; height: .6rem; border-radius: 9999px; background: #0f9d6c; animation: ping 1.1s ease-out 3; }}
.connector {{ position: absolute; left: 2.5rem; top: -1.5rem; height: 1.5rem; width: 2px;
  background: repeating-linear-gradient(#9aa3c2 0 4px, transparent 4px 8px); animation: flow 1s linear 4; }}
.accent-bar {{ position: absolute; top: 0; left: 1rem; right: 1rem; height: 3px; border-radius: 0 0 3px 3px;
  background: var(--fg); transform: scaleX(.35); transform-origin: left; transition: transform .45s ease; }}
a:hover .accent-bar, a:focus-visible .accent-bar {{ transform: scaleX(1); }}
.tile .logo {{ transition: transform .3s ease; }}
.tile:hover .logo {{ transform: scale(1.14); }}
.filter[aria-pressed="true"] {{ background: var(--primary); border-color: var(--primary); color: #fff; }}
.filter[aria-pressed="true"] .filter-count {{ background: rgba(255,255,255,.22); }}
.to-top {{ opacity: 0; visibility: hidden; transform: translateY(12px); transition: opacity .25s, transform .25s, visibility .25s; }}
.to-top.show {{ opacity: 1; visibility: visible; transform: none; }}
.enter {{ animation: enter .7s cubic-bezier(.2,.7,.2,1) both; animation-delay: var(--delay, 0ms); }}
.js .reveal {{ opacity: 0; transform: translateY(18px); }}
.js .reveal.shown {{ opacity: 1; transform: none;
  transition: opacity .55s ease var(--delay, 0ms), transform .55s cubic-bezier(.2,.7,.2,1) var(--delay, 0ms); }}
.js .reveal.pop {{ animation: enter .45s ease both; animation-delay: var(--delay, 0ms); }}
@keyframes enter {{ from {{ opacity: 0; transform: translateY(16px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes drift {{ from {{ transform: translate(-40px, 28px) scale(.85); }} to {{ transform: none; }} }}
@keyframes draw {{ from {{ background-size: 0% .32em; }} to {{ background-size: 100% .32em; }} }}
@keyframes ping {{ 0% {{ box-shadow: 0 0 0 0 rgba(15,157,108,.45); }} 100% {{ box-shadow: 0 0 0 .55rem rgba(15,157,108,0); }} }}
@keyframes flow {{ to {{ background-position: 0 8px; }} }}
@media (prefers-reduced-motion: reduce) {{
  html {{ scroll-behavior: auto; }}
  *, *::before, *::after {{ animation: none !important; transition: none !important; }}
  .js .reveal {{ opacity: 1; transform: none; }}
}}
@media print {{ .js .reveal {{ opacity: 1; transform: none; }} }}"""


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

// Active section, progress bar and back-to-top button
const links = [...document.querySelectorAll('[data-link]')];
const pill = document.getElementById('nav-pill');
const progress = document.getElementById('progress');
const toTop = document.getElementById('to-top');
const sections = ['stack', 'projects', 'experience', 'contact'].map((id) => document.getElementById(id));
// Remember the clicked section, because short sections share the end of the page
let chosen = '';
links.forEach((a) => a.addEventListener('click', () => { chosen = a.dataset.link; setTimeout(onScroll, 50); }));
['wheel', 'touchstart', 'keydown'].forEach((type) => addEventListener(type, () => { chosen = ''; }, { passive: true }));
function onScroll() {
  const max = document.documentElement.scrollHeight - innerHeight;
  progress.style.transform = `scaleX(${max > 0 ? Math.min(scrollY / max, 1) : 0})`;
  toTop.classList.toggle('show', scrollY > 600);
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
const items = document.querySelectorAll('.reveal');
if ('IntersectionObserver' in window) {
  const watcher = new IntersectionObserver((entries) => entries.forEach((entry) => {
    if (entry.isIntersecting) { entry.target.classList.add('shown'); watcher.unobserve(entry.target); }
  }), { threshold: 0.05 });
  items.forEach((el) => watcher.observe(el));
} else {
  items.forEach((el) => el.classList.add('shown'));
}

// Project filter
const filters = [...document.querySelectorAll('[data-filter]')];
const groups = [...document.querySelectorAll('[data-group]')];
filters.forEach((button) => button.addEventListener('click', () => {
  const choice = button.dataset.filter;
  filters.forEach((b) => b.setAttribute('aria-pressed', b === button));
  groups.forEach((group) => {
    group.hidden = !(choice === 'all' || group.dataset.group === choice);
    group.querySelectorAll('.reveal').forEach((el) => {
      el.classList.remove('pop');
      if (!group.hidden) { void el.offsetWidth; el.classList.add('shown', 'pop'); }
    });
  });
  onScroll();
}));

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
  --color-page: var(--page);
  --color-card: var(--card);
  --color-line: var(--line);
  --color-ink: var(--ink);
  --color-text: var(--body);
  --color-primary: var(--primary);
  --color-primary-dark: var(--primary-dark);
  --shadow-soft: 0 1px 2px rgb(31 36 51 / .05), 0 4px 14px rgb(31 36 51 / .04);
  --shadow-lift: 0 2px 6px rgb(31 36 51 / .06), 0 14px 32px rgb(31 36 51 / .10);
  --font-sans: "IBM Plex Sans", ui-sans-serif, system-ui, sans-serif;
}}
{custom_css()}
""", encoding="utf-8")
    cli = WEB / "node_modules" / "@tailwindcss" / "cli" / "dist" / "index.mjs"
    subprocess.run(["node", str(cli), "-i", "input.css", "-o", "output.css", "--minify"], cwd=WEB, check=True,
                   capture_output=True)
    return (WEB / "output.css").read_text(encoding="utf-8").strip()


def main():
    body = page_body()
    favicon = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
               "%3Crect width='32' height='32' rx='9' fill='%234f46e5'/%3E%3Ctext x='16' y='21.5' "
               "font-family='Arial' font-size='14' font-weight='700' text-anchor='middle' fill='%23fff'%3EHA"
               "%3C/text%3E%3C/svg%3E")
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{data.C['page']}">
<title>{NAME} | {data.ROLE}</title>
<meta name="description" content="{esc(DESCRIPTION)}">
<meta property="og:title" content="{NAME}">
<meta property="og:description" content="{esc(DESCRIPTION)}">
<meta property="og:type" content="website">
<link rel="icon" href="{favicon}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
/* Styles (built with Tailwind CSS) */
{stylesheet(body)}
</style>
<script>document.documentElement.classList.add('js');</script>
<noscript><style>header{{position:static}}#top{{padding-top:1.5rem}}#menu-button{{display:none}}</style></noscript>
</head>
<body class="bg-page font-sans leading-relaxed text-text antialiased">
{body}
<script>{SCRIPT}</script>
</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"{OUT.name}: {len(page) // 1024} KB, {len(data.PROJECTS)} projects")


if __name__ == "__main__":
    main()
