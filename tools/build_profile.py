# Profile builder: creates assets/*.svg and README.md
# Run: python build_profile.py   (needs fonttools and uharfbuzz)
import html
import io
import pathlib
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

# Paths and links
TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
ASSETS = ROOT / "assets"
ICONS = TOOLS / "icons"
RAW = "https://raw.githubusercontent.com/Hamza2-2/Hamza2-2/main/assets/"
GITHUB = "https://github.com/Hamza2-2"
ALL_PROJECTS = f"{GITHUB}?tab=repositories"
SITE = "https://hamza2-2.github.io"
EMAIL = "hamzaafzal.contact@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/hamza-afzal-754856253/"

# One indigo accent on neutrals that match GitHub's light and dark pages
LIGHT = dict(card="#ffffff", panel="#f6f8fa", line="#d1d9e0", ink="#1f2328", body="#59636e",
             accent="#4338ca", tint="#eef2ff", edge="#c7d2fe", primary="#4f46e5", white="#ffffff")
DARK = dict(card="#151b23", panel="#0d1117", line="#3d444d", ink="#f0f6fc", body="#9198a1",
            accent="#a5b4fc", tint="#21264a", edge="#434a8f", primary="#4f46e5", white="#ffffff")

# Image widths: one wide card or two halves fill the same 836px row
CARD_WIDTH = 276
HALF_WIDTH = 416
ROW_WIDTH = 836

# Phone image width, and the side margin that lines it up with the cards
PHONE_WIDTH = 293
PHONE_EDGE = 8.5

# Introduction
ROLE = "Machine learning and software engineering"
SUMMARY = "I build machine learning models and the applications that put them to use."
OPEN_TO = "Open to software engineering and ML research roles"
LOCATION = "Islamabad, Pakistan"
NOW = "Lab Instructor, Bahria University"

# Code window text for wide screens and phones
CODE = [
    'const hamza = {',
    '  focus: ["machine learning", "web", "mobile"],',
    f'  now: "{NOW}",',
    '  openTo: [',
    '    "software engineering",',
    '    "ML research",',
    '  ],',
    '};',
]
CODE_PHONE = [
    'const hamza = {',
    '  focus: [',
    '    "machine learning",',
    '    "web", "mobile",',
    '  ],',
    '  now: "Lab Instructor",',
    '  at: "Bahria University",',
    '  openTo: [',
    '    "software engineering",',
    '    "ML research",',
    '  ],',
    '};',
]
TOKENS = re.compile(r'"[^"]*"|[A-Za-z]+|\s+|[^\sA-Za-z"]')

# Contact cards: file name, icon, title, text, link, main button
CONTACTS = [
    ("portfolio", "lu:globe", "Portfolio", "hamza2-2.github.io", SITE, True),
    ("email", "si:gmail", "Email", EMAIL, f"mailto:{EMAIL}", False),
    ("linkedin", "si:linkedin", "LinkedIn", "in/hamza-afzal-754856253", LINKEDIN, False),
]

# Tech stack: file name, title, icons
STACK = [
    ("languages", "Languages", [
        ("si:python", "Python"), ("si:cplusplus", "C++"), ("si:openjdk", "Java"), ("si:dart", "Dart"),
        ("si:javascript", "JavaScript"), ("si:html5", "HTML5"), ("si:css3", "CSS3")]),
    ("ai", "AI and data", [
        ("si:pytorch", "PyTorch"), ("si:tensorflow", "TensorFlow"), ("si:keras", "Keras"),
        ("si:scikitlearn", "scikit-learn"), ("si:opencv", "OpenCV"), ("si:numpy", "NumPy"),
        ("si:pandas", "pandas"), ("si:spacy", "spaCy")]),
    ("web", "Web and mobile", [
        ("si:react", "React"), ("si:vite", "Vite"), ("si:tailwindcss", "Tailwind"),
        ("si:nodedotjs", "Node.js"), ("si:express", "Express"), ("si:flask", "Flask"),
        ("si:django", "Django"), ("si:flutter", "Flutter")]),
    ("tools", "Data and tools", [
        ("si:mongodb", "MongoDB"), ("si:mysql", "MySQL"), ("si:git", "Git"), ("si:jupyter", "Jupyter"),
        ("si:arduino", "Arduino"), ("si:espressif", "ESP8266"), ("si:cisco", "Cisco")]),
]

# Featured projects, the first one is shown wide
PY = ("si:python", "Python")
PROJECTS = [
    dict(slug="digital-twin", icon="radar", title="Semantic-Aware Digital Twin", badge="Final year project",
         repo="Semantic-Aware-Digital-Twin-Through-Mutli-Modal-Scene-Classificaiton-and-Event-Detection",
         text="Spots emergencies in city video and sound and maps them. Accuracy: 94% video, 88.13% audio.",
         flow=["Video and audio", "Classify the scene", "Alert on a map"],
         tech=[("si:flutter", "Flutter"), ("si:pytorch", "PyTorch"), ("si:flask", "Flask")]),
    dict(slug="llm-gateway", icon="shield-check", title="LLM Security Gateway", repo="LLM-Security-Gateway",
         text="Checks AI prompts for attacks and private data, then allows, masks or blocks them.",
         flow=["Prompt", "Safety checks", "Allow, mask or block"],
         tech=[PY, ("lu:shield-check", "Presidio"), ("si:flask", "Flask")]),
    dict(slug="electricity-theft", icon="zap", title="Electricity Theft Detection",
         repo="Electricity-Theft-Detection-ANN-FL",
         text="Grades how suspicious a customer's electricity use looks and explains why.",
         flow=["Usage records", "Suspicion grade", "Reasons shown"],
         tech=[("si:pytorch", "PyTorch"), ("si:scikitlearn", "scikit-learn"), PY]),
    dict(slug="taste-ai", icon="chef-hat", title="Taste AI",
         repo="Taste-AI-Smart-Food-Recommendation-Flutter-Application",
         text="A recipe app that suggests dishes from your ingredients, tastes or nutrition targets.",
         flow=["Ingredients or targets", "Recipe matching", "Suggested dishes"],
         tech=[("si:flutter", "Flutter"), ("si:django", "Django"), ("si:scikitlearn", "scikit-learn")]),
    dict(slug="coffee-store", icon="coffee", title="Sattar Baksh Café", repo="Sattar-Baksh-Cafe-and-Barista",
         text="A coffee shop website with a cart, wishlist, guest checkout and an admin dashboard.",
         flow=["Menu", "Cart and checkout", "Admin dashboard"],
         tech=[("si:react", "React"), ("si:express", "Express"), ("lu:database", "MySQL")]),
]

# Brand colours
BRAND = {"python": "#3776AB", "cplusplus": "#00599C", "openjdk": "#E76F00", "dart": "#0175C2",
         "javascript": "#C9A800", "html5": "#E34F26", "css3": "#1572B6", "pytorch": "#EE4C2C",
         "tensorflow": "#FF6F00", "keras": "#D00000", "scikitlearn": "#E8870E", "opencv": "#5C3EE8",
         "numpy": "#4D77CF", "pandas": "#150458", "spacy": "#09A3D5", "react": "#0A9FC4",
         "vite": "#646CFF", "tailwindcss": "#0891B2", "nodedotjs": "#3C873A", "express": "#303030",
         "flask": "#303030", "django": "#0C4B33", "flutter": "#02569B", "mongodb": "#3F8F3F",
         "mysql": "#4479A1", "git": "#F05032", "jupyter": "#E46E2E", "arduino": "#00878F",
         "espressif": "#E7352C", "cisco": "#1BA0D7", "gmail": "#EA4335", "linkedin": "#0A66C2",
         "github": "#1f2328"}

# Seconds for one round of the typing and project step effects, and the pause before typing
TYPING = 14
HOLD = 1.4
STEPS = 6

# Shared animations
STYLE = (
    "@keyframes grow{0%,100%{transform:scaleX(1)}35%{transform:scaleX(.3)}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 2s ease-in-out .4s 2}"
    "@keyframes lift{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}"
    ".lift{animation:lift 1.1s ease-in-out 2 both}"
    "@keyframes nudge{0%,100%{transform:translate(0,0)}50%{transform:translate(3px,-3px)}}"
    ".nudge{animation:nudge 1.1s ease-in-out .6s 3}"
    "@keyframes draw{from{transform:scaleX(.15)}to{transform:scaleX(1)}}"
    ".draw{transform-box:fill-box;animation:draw 1.2s cubic-bezier(.2,.7,.2,1) .2s both}"
    ".to-left{transform-origin:right}.to-right{transform-origin:left}"
    "@keyframes rise{from{transform:translateY(8px)}to{transform:translateY(0)}}"
    ".rise{animation:rise .8s cubic-bezier(.2,.7,.2,1) both}"
    ".cover,.caret,.ring,.dot{opacity:0}"
)
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


# Colour helpers
def luminance(colour):
    channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def mix(a, b, amount):
    pairs = zip((int(a[i:i + 2], 16) for i in (1, 3, 5)), (int(b[i:i + 2], 16) for i in (1, 3, 5)))
    return "#" + "".join(f"{round(x + (y - x) * amount):02x}" for x, y in pairs)


# Logo colour that stays visible on the card of a theme
def brand_colour(name, theme=LIGHT):
    colour = BRAND[name].lower()
    for _ in range(14):
        if contrast(colour, theme["card"]) >= 3:
            break
        colour = mix(colour, theme["ink"], 0.12)
    return colour


# Colour variables of one theme
def variables(theme, brands):
    colours = dict(theme, **{f"b-{name}": brand_colour(name, theme) for name in sorted(brands)})
    return ":root{" + ";".join(f"--{key}:{value}" for key, value in colours.items()) + "}"


def paint(colour):
    return "none" if colour == "none" else f"var(--{colour})"


# Font loading and measuring
class Face:
    def __init__(self, path, axes=None):
        font = TTFont(path)
        if axes:
            instantiateVariableFont(font, axes, inplace=True)
        buf = io.BytesIO()
        font.save(buf)
        data = buf.getvalue()
        self.font = TTFont(io.BytesIO(data))
        self.glyphs = self.font.getGlyphSet()
        self.order = self.font.getGlyphOrder()
        self.upem = self.font["head"].unitsPerEm
        self.hb_font = hb.Font(hb.Face(data))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {"kern": True, "liga": False, "calt": False})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, text, size):
        return sum(p.x_advance for p in self.shape(text)[1]) * size / self.upem

    def wrap(self, text, size, limit):
        lines = [""]
        for word in text.split():
            trial = f"{lines[-1]} {word}".strip()
            if lines[-1] and self.width(trial, size) > limit:
                lines.append(word)
            else:
                lines[-1] = trial
        return lines


def num(value):
    out = f"{value:.1f}"
    return out[:-2] if out.endswith(".0") else out


# SVG drawing
class Canvas:
    def __init__(self, width, height, label):
        self.w, self.h, self.label = width, height, label
        self.parts, self.css, self.brands = [], [], set()

    def add(self, markup):
        self.parts.append(markup)

    def text(self, face, s, x, y, size, colour, anchor="start", limit=None):
        infos, positions = face.shape(s)
        scale = size / face.upem
        width = face.width(s, size)
        if limit and width > limit:
            raise SystemExit(f"text too wide: {s!r} is {width:.0f}px, limit {limit}")
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        if x < 0 or x + width > self.w:
            raise SystemExit(f"text leaves canvas: {s!r}")
        pen = SVGPathPen(face.glyphs, ntos=num)
        cursor = 0
        for info, pos in zip(infos, positions):
            if info.codepoint == 0:
                raise SystemExit(f"font lacks a glyph used in {s!r}")
            matrix = (scale, 0, 0, -scale, x + (cursor + pos.x_offset) * scale, y - pos.y_offset * scale)
            face.glyphs[face.order[info.codepoint]].draw(TransformPen(pen, matrix))
            cursor += pos.x_advance
        self.add(f'<path style="fill:{paint(colour)}" d="{pen.getCommands()}"/>')
        return width

    def rect(self, x, y, w, h, fill="card", stroke=None, rx=12, extra=""):
        line = f";stroke:{paint(stroke)}" if stroke else ""
        self.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{num(rx)}" '
                 f'style="fill:{paint(fill)}{line}"{extra}/>')

    # Icon with its top left corner at x, y
    def icon(self, key, x, y, size, colour=None, wide=None):
        kind, name = key.split(":")
        source = (ICONS / f"{kind}-{name}.svg").read_text(encoding="utf-8")
        scale = size / 24
        if kind == "si":
            paths = re.findall(r'<path d="([^"]+)"', source)
            left, top = 0, 0
            if wide:
                pen = BoundsPen(None)
                for d in paths:
                    parse_path(d, pen)
                x0, y0, x1, y1 = pen.bounds
                scale = min(wide / (x1 - x0), size / (y1 - y0))
                left = (size - (x1 - x0) * scale) / 2 - x0 * scale
                top = (size - (y1 - y0) * scale) / 2 - y0 * scale
            if not colour:
                self.brands.add(name)
                colour = f"b-{name}"
            body = "".join(f'<path d="{d}"/>' for d in paths)
            self.add(f'<g transform="translate({num(x + left)} {num(y + top)}) scale({scale:.3f})" '
                     f'style="fill:{paint(colour)}">{body}</g>')
        else:
            body = " ".join(re.search(r"<svg[^>]*>(.*)</svg>", source, re.S).group(1).split())
            self.add(f'<g transform="translate({num(x)} {num(y)}) scale({scale:.3f})" '
                     f'style="fill:none;stroke:{paint(colour or "accent")}" stroke-width="1.9" '
                     f'stroke-linecap="round" stroke-linejoin="round">{body}</g>')

    # Write light, dark or phone files; the phone file follows the device theme itself
    def save(self, name, modes=("light", "dark")):
        for mode in modes:
            if mode == "phone":
                theme = (variables(LIGHT, self.brands)
                         + "@media (prefers-color-scheme:dark){" + variables(DARK, self.brands) + "}")
            else:
                theme = variables(DARK if mode == "dark" else LIGHT, self.brands)
            svg = (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img" aria-label={quoteattr(self.label)}>'
                f"<title>{escape(self.label)}</title><style>{theme}{STYLE}{''.join(self.css)}{REDUCED}</style>"
                + "".join(self.parts)
                + "</svg>\n"
            )
            ET.fromstring(svg)
            suffix = "" if mode == "light" else f"-{mode}"
            (ASSETS / f"{name}{suffix}.svg").write_text(svg, encoding="utf-8", newline="\n")


# Alt text
def tech_list(tech):
    return ", ".join(label for _, label in tech)


def project_alt(p):
    badge = f"{p['badge']}. " if p.get("badge") else ""
    return (f"{p['title']}. {badge}{p['text']} How it works: {', then '.join(p['flow'])}. "
            f"Built with {tech_list(p['tech'])}. View code.")


INTRO_ALT = f"{ROLE}. {SUMMARY} {LOCATION}. Now: {NOW}. {OPEN_TO}."


# Code window: shows the full text, then types it again
def code_window(c, f, x, y, w, lines, size, step):
    h = 40 + len(lines) * step + 8
    c.rect(x, y, w, h, "panel", "line", rx=12)
    c.rect(x, y + 30, w, 1, "line", rx=0)
    for i in range(3):
        c.add(f'<circle cx="{num(x + 17 + i * 13)}" cy="{num(y + 15.5)}" r="4" style="fill:var(--line)"/>')
    c.text(f["regular"], "profile.js", x + w / 2, y + 20, 11.5, "body", "middle")
    advance = f["mono"].width("m", size)
    start = x + 36
    c.add(f'<clipPath id="window"><rect x="{num(x + 1)}" y="{num(y + 31)}" width="{num(w - 2)}" '
          f'height="{num(h - 32)}" rx="11"/></clipPath><g class="code">')
    for i, line in enumerate(lines):
        base = y + 50 + i * step
        c.text(f["mono"], str(i + 1), x + 24, base, size - 1.5, "body", "end")
        column = 0
        for token in TOKENS.findall(line):
            if token.strip():
                colour = ("accent" if token.startswith('"') or token == "const"
                          else "ink" if token[0].isalpha() else "body")
                c.text(f["mono"], token, start + column * advance, base, size, colour,
                       limit=x + w - 8 - (start + column * advance))
            column += len(token)
    c.add('<g clip-path="url(#window)">')
    rate = 6.0 / sum(len(line.strip()) for line in lines)
    clock = HOLD + 0.5
    hold = HOLD / TYPING * 100
    for i, line in enumerate(lines):
        base = y + 50 + i * step
        indent = len(line) - len(line.lstrip())
        chars = len(line) - indent
        x0 = start + indent * advance
        begin, end = clock / TYPING * 100, (clock + chars * rate) / TYPING * 100
        clock += chars * rate + 0.08
        shown = 99.9 if i == len(lines) - 1 else end
        c.css.append(
            f"@keyframes t{i}{{0%,{hold - 0.01:.2f}%{{opacity:0;transform:translateX(0)}}"
            f"{hold:.2f}%,{begin:.2f}%{{opacity:1;transform:translateX(0);animation-timing-function:steps({chars},end)}}"
            f"{end:.2f}%,100%{{opacity:1;transform:translateX({chars * advance:.1f}px)}}}}"
            f".t{i}{{animation:t{i} {TYPING}s linear infinite}}"
            f"@keyframes c{i}{{0%{{opacity:0}}{begin:.2f}%{{opacity:1}}{shown:.2f}%,100%{{opacity:0}}}}"
            f".c{i}{{animation:c{i} {TYPING}s steps(1,end) infinite}}"
            f"@keyframes h{i}{{0%{{opacity:1}}{end + 0.05:.2f}%,100%{{opacity:0}}}}"
            f".h{i}{{animation:h{i} {TYPING}s steps(1,end) infinite}}")
        c.add(f'<g class="cover t{i}">')
        c.rect(x0, base - size - 1, x + w - x0, step, "panel", rx=0, extra=f' class="h{i}"')
        c.rect(x0 + 1, base - size, 2, size + 3, "primary", rx=1, extra=f' class="caret c{i}"')
        c.add("</g>")
    c.add("</g></g>")
    fade = 0.35 / TYPING * 100
    c.css.append(f"@keyframes cycle{{0%,{hold - fade:.2f}%{{opacity:1}}{hold:.2f}%{{opacity:0}}"
                 f"{hold + fade:.2f}%,100%{{opacity:1}}}}.code{{animation:cycle {TYPING}s linear infinite}}")


# Introduction banner
def intro(f, phone):
    width, height = (PHONE_WIDTH, 442) if phone else (ROW_WIDTH, 236)
    edge = PHONE_EDGE if phone else 0
    left, inner, mid = 3 + edge, width - 6 - 2 * edge, width / 2
    c = Canvas(width, height, INTRO_ALT)
    c.add('<defs><pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">'
          '<circle cx="3" cy="3" r="1" style="fill:var(--line)"/></pattern></defs>')
    c.rect(left, 3, inner, height - 6, "card", "line", rx=16)
    c.add(f'<rect x="{num(left + 6)}" y="9" width="{num(inner - 12)}" height="{height - 18}" fill="url(#dots)" '
          f'opacity="0.6"/>')
    c.add('<g class="rise">')
    if phone:
        c.text(f["bold"], "Machine learning and", mid, 40, 19, "ink", "middle", inner - 20)
        c.text(f["bold"], "software engineering", mid, 65, 19, "ink", "middle", inner - 20)
        c.rect(mid - 28, 76, 56, 3.5, "primary", rx=1.75, extra=' class="grow"')
        y = 102
        for line in f["regular"].wrap(SUMMARY, 12.5, 236):
            c.text(f["regular"], line, mid, y, 12.5, "body", "middle", 244)
            y += 18
        place = f["regular"].width(LOCATION, 12.5) + 18
        c.icon("lu:map-pin", mid - place / 2, y - 3, 13)
        c.text(f["regular"], LOCATION, mid - place / 2 + 18, y + 8, 12.5, "body")
    else:
        c.text(f["bold"], "Machine learning and", 30, 68, 29, "ink", limit=370)
        c.text(f["bold"], "software engineering", 30, 106, 29, "ink", limit=370)
        c.rect(30, 121, 78, 4, "primary", rx=2, extra=' class="grow"')
        for i, line in enumerate(f["regular"].wrap(SUMMARY, 14, 340)):
            c.text(f["regular"], line, 30, 152 + i * 21, 14, "body", limit=370)
        c.icon("lu:map-pin", 30, 192, 15)
        c.text(f["regular"], LOCATION, 51, 204.5, 13.5, "body")
    c.add("</g>")
    if phone:
        code_window(c, f, left + 8, 188, inner - 16, CODE_PHONE, 10.5, 16)
    else:
        code_window(c, f, 420, 26, 394, CODE, 11.5, 17)
    c.save("intro", ("phone",) if phone else ("light", "dark"))


# Contact card, the portfolio one drawn as the main button
def contact_card(f, slug, icon, title, text, main):
    c = Canvas(CARD_WIDTH, 62, f"{title}: {text}")
    ink, body, accent = ("white", "white", "white") if main else ("ink", "body", "accent")
    c.rect(3, 3, 270, 56, "primary" if main else "card", None if main else "line", rx=14)
    c.rect(13, 14, 34, 34, "white" if main else "tint", rx=10, extra=' opacity="0.18"' if main else "")
    c.icon(icon, 21, 22, 18, accent if main or icon.startswith("lu:") else None)
    c.text(f["bold"], title, 58, 28, 13, ink)
    c.text(f["regular"], text, 58, 46, 11.5, body, limit=190)
    c.add('<g class="nudge">')
    c.icon("lu:arrow-up-right", 249, 14, 14, accent)
    c.add("</g>")
    c.save(f"contact-{slug}")


# Section title: indigo pill with a count between two lines
def banner(f, slug, title, count, icon, phone):
    width = PHONE_WIDTH if phone else ROW_WIDTH
    edge = PHONE_EDGE if phone else 0
    c = Canvas(width, 56, title)
    label = f["bold"].width(title, 14)
    chip = f["bold"].width(str(count), 11.5) + 16
    pill = 40 + label + 10 + chip + 9
    x = (width - pill) / 2
    c.rect(edge + 3, 27.5, x - edge - 17, 1.5, "line", rx=0.75, extra=' class="draw to-left"')
    c.rect(x + pill + 14, 27.5, width - edge - x - pill - 17, 1.5, "line", rx=0.75, extra=' class="draw to-right"')
    c.rect(x, 10, pill, 36, "primary", rx=18)
    c.icon(f"lu:{icon}", x + 16, 20, 16, "white")
    c.text(f["bold"], title, x + 40, 33, 14, "white")
    c.rect(x + 50 + label, 19, chip, 18, "white", rx=9, extra=' opacity="0.2"')
    c.text(f["bold"], str(count), x + 50 + label + chip / 2, 32, 11.5, "white", "middle")
    c.save(f"banner-{slug}", ("phone",) if phone else ("light", "dark"))


# Tech stack card, one per category
def stack_card(f, slug, title, items, phone):
    if phone:
        width, edge, tile_h, icon, label, gap = PHONE_WIDTH, PHONE_EDGE, 68, 30, 10.5, 5
    else:
        width, edge, tile_h, icon, label, gap = HALF_WIDTH, 0, 88, 40, 12.5, 8
    rows = (len(items) + 3) // 4
    height = 56 + rows * (tile_h + gap) - gap + 15
    left, inner = 3 + edge, width - 6 - 2 * edge
    side = 10 if phone else 14
    tile_w = (inner - 2 * side - 3 * gap) / 4
    c = Canvas(width, height, f"{title}: {tech_list(items)}")
    c.rect(left, 3, inner, height - 6, "card", "line", rx=14)
    c.add(f'<path d="M{num(left + .5)} 17 a13.5 13.5 0 0 1 13.5 -13.5 h{num(inner - 28)} a13.5 13.5 0 0 1 '
          f'13.5 13.5 v27 h-{num(inner - 1)} z" style="fill:var(--tint)"/>')
    c.text(f["bold"], title, left + side + 2, 29, 13.5 if phone else 15, "accent")
    c.rect(left + inner - side - 34, 22, 34, 3.5, "primary", rx=1.75, extra=' class="grow"')
    for i, (key, name) in enumerate(items):
        row_number, column = divmod(i, 4)
        in_row = min(4, len(items) - row_number * 4)
        start = left + side + (4 - in_row) * (tile_w + gap) / 2
        x = start + column * (tile_w + gap)
        top = 53 + row_number * (tile_h + gap)
        c.rect(x, top, tile_w, tile_h, "card", "line", rx=11)
        c.add(f'<g class="lift" style="animation-delay:{0.3 + i * 0.22:.2f}s">')
        c.icon(key, x + tile_w / 2 - icon / 2, top + (10 if phone else 14), icon, wide=icon * 1.45)
        c.add("</g>")
        c.text(f["regular"], name, x + tile_w / 2, top + tile_h - (11 if phone else 14), label, "body",
               "middle", tile_w - 2)
    c.save(f"stack-{slug}", ("phone",) if phone else ("light", "dark"))


# Three step strip: each step lights up and a dot travels to the next
def flow_strip(c, f, steps, x, y, width, height, gap, size):
    box = (width - 2 * gap) / 3
    middle = y + height / 2
    travel = gap - 8
    c.css.append(
        f"@keyframes step{{0%{{opacity:0}}5%,22%{{opacity:1}}30%,100%{{opacity:0}}}}"
        f".ring{{animation:step {STEPS}s ease-in-out infinite}}.s1{{animation-delay:2.1s}}.s2{{animation-delay:4.2s}}"
        f"@keyframes pass{{0%{{opacity:0;transform:translateX(0)}}2%{{opacity:1}}"
        f"13%{{opacity:1;transform:translateX({travel:.1f}px)}}15%,100%{{opacity:0;transform:translateX({travel:.1f}px)}}}}"
        f".dot{{animation:pass {STEPS}s ease-in-out infinite}}.d0{{animation-delay:1.35s}}.d1{{animation-delay:3.45s}}")
    for i, label in enumerate(steps):
        left = x + i * (box + gap)
        c.rect(left, y, box, height, "tint", "edge", rx=9)
        c.rect(left, y, box, height, "none", "primary", rx=9, extra=f' stroke-width="1.8" class="ring s{i}"')
        lines = f["regular"].wrap(label, size, box - 8)
        if len(lines) > 2:
            raise SystemExit(f"step is too long: {label}")
        for n, line in enumerate(lines):
            c.text(f["regular"], line, left + box / 2, middle + size * .36 + (n - (len(lines) - 1) / 2) * (size + 2),
                   size, "ink", "middle", box - 4)
        if i < 2:
            c.rect(left + box + 3, middle - 1, gap - 6, 2, "edge", rx=1)
            c.add(f'<circle cx="{num(left + box + 4)}" cy="{num(middle)}" r="3.5" class="dot d{i}" '
                  f'style="fill:var(--primary)"/>')


# Project card: wide, half row or phone
def project_card(f, p, size):
    phone = size == "phone"
    width = {"wide": ROW_WIDTH, "half": HALF_WIDTH, "phone": PHONE_WIDTH}[size]
    edge = PHONE_EDGE if phone else 0
    left, inner = 3 + edge, width - 6 - 2 * edge
    right = left + inner
    lines = f["regular"].wrap(p["text"], 12.5, inner - 28)
    rows = len(lines) if phone else 2 if size == "half" else 1
    if len(lines) > rows:
        raise SystemExit(f"{p['slug']}: description needs {len(lines)} lines, limit {rows}")
    flow_top = 76 + rows * 18
    flow_height = 44 if phone else 36
    foot = flow_top + flow_height + 14
    height = foot + (76 if phone else 44) + 6
    c = Canvas(width, height, project_alt(p))
    c.rect(left, 3, inner, height - 6, "card", "line", rx=14)
    c.add('<g class="rise">')
    c.rect(left + 12, 16, 36, 36, "tint", rx=10)
    c.icon(f"lu:{p['icon']}", left + 21, 25, 18)
    badge = p.get("badge")
    badge_width = f["bold"].width(badge, 11) + 22 if badge else 0
    title = f["bold"].wrap(p["title"], 13.5 if phone else 15, inner - 74)
    for i, line in enumerate(title):
        c.text(f["bold"], line, left + 58, (39.5 if len(title) == 1 else 31) + i * 17, 13.5 if phone else 15, "ink",
               limit=inner - 68 - (0 if phone else badge_width))
    for i, line in enumerate(lines):
        c.text(f["regular"], line, left + 14, 74 + i * 18, 12.5, "body", limit=inner - 24)
    c.add("</g>")
    flow_strip(c, f, p["flow"], left + 14, flow_top, inner - 28, flow_height,
               {"wide": 56, "half": 24, "phone": 16}[size], 10.5 if phone else 11.5)
    c.rect(left + 14, foot, inner - 28, 1, "line", rx=0)
    x = left + 14
    for icon, label in p["tech"]:
        c.icon(icon, x, foot + 15, 13, "accent" if icon.startswith("lu:") else None)
        x += 17 + c.text(f["regular"], label, x + 17, foot + 26, 11.5, "ink") + 12
    button_top = foot + (40 if phone else 7)
    button_left = right - 14 - 96
    if x - 12 > (right - 12 if phone else button_left - 8):
        raise SystemExit(f"{p['slug']}: technology names are too wide ({x - 12:.0f}px)")
    c.rect(button_left, button_top, 96, 29, "primary", rx=14.5)
    c.text(f["bold"], "View code", button_left + 14, button_top + 19, 11.5, "white")
    c.add('<g class="nudge">')
    c.icon("lu:arrow-up-right", button_left + 74, button_top + 8.5, 12, "white")
    c.add("</g>")
    if badge:
        at = (left + 14, button_top + 3.5) if phone else (right - 14 - badge_width, 22)
        c.rect(at[0], at[1], badge_width, 22, "tint", "edge", rx=11)
        c.text(f["bold"], badge, at[0] + badge_width / 2, at[1] + 15, 11, "accent", "middle")
    c.save(f"project-{p['slug']}", ("phone",) if phone else ("light", "dark"))


# Button that opens the full repository list
def projects_button(f):
    label = "All projects on GitHub"
    c = Canvas(CARD_WIDTH, 56, label)
    text = f["bold"].width(label, 14)
    start = (CARD_WIDTH - (18 + 10 + text + 8 + 15)) / 2
    c.rect(start - 22, 8, CARD_WIDTH - 2 * (start - 22), 40, "primary", rx=20)
    c.icon("si:github", start, 19, 18, "white")
    c.text(f["bold"], label, start + 28, 33, 14, "white")
    c.add('<g class="nudge">')
    c.icon("lu:arrow-up-right", start + 36 + text, 20.5, 15, "white")
    c.add("</g>")
    c.save("button-projects", ("light",))


# Section titles: file name, title, count, icon
def sections():
    tools = sum(len(items) for *_, items in STACK)
    return [("stack", "Tech stack", tools, "layers"),
            ("projects", "Featured projects", len(PROJECTS), "folder-git-2")]


# README helpers
def image(name, width, alt):
    return f'<img src="{RAW}{name}.svg" width="{width}" alt="{html.escape(alt, quote=True)}">'


# Phone source first: GitHub rewrites any source that mentions the colour theme
def picture(name, width, alt, phone=True):
    sources = f'<source media="(max-width: 600px)" srcset="{RAW}{name}-phone.svg">' if phone else ""
    sources += f'<source media="(prefers-color-scheme: dark)" srcset="{RAW}{name}-dark.svg">'
    return f"<picture>{sources}{image(name, width, alt)}</picture>"


def link(href, inner):
    return f'<a href="{html.escape(href, quote=True)}">{inner}</a>'


def row(items):
    return '<p align="center">\n' + "\n".join(items) + "\n</p>"


def heading(slug, title):
    return f'<h3 align="center">{picture(f"banner-{slug}", ROW_WIDTH, title)}</h3>'


def readme():
    stack_title, projects_title = sections()
    cards = [link(f"{GITHUB}/{p['repo']}", picture(f"project-{p['slug']}", ROW_WIDTH if i == 0 else HALF_WIDTH,
                                                   project_alt(p))) for i, p in enumerate(PROJECTS)]
    blocks = [
        "<!-- Introduction -->",
        row([picture("intro", ROW_WIDTH, INTRO_ALT)]),
        "<!-- Contact -->",
        row([link(href, picture(f"contact-{slug}", CARD_WIDTH, f"{title}: {text}", phone=False))
             for slug, _, title, text, href, _ in CONTACTS]),
        "<!-- Tech stack -->",
        heading(*stack_title[:2]),
        row([picture(f"stack-{s}", HALF_WIDTH, f"{t}: {tech_list(items)}") for s, t, items in STACK]),
        "<!-- Featured projects -->",
        heading(*projects_title[:2]),
        row(cards),
        "<!-- All projects -->",
        row([link(ALL_PROJECTS, image("button-projects", CARD_WIDTH, "All projects on GitHub"))]),
    ]
    (ROOT / "README.md").write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")


# Stop the build if any text colour is hard to read
def check_colours():
    for name, theme in (("light", LIGHT), ("dark", DARK)):
        for fore in ("ink", "body", "accent"):
            for back in ("card", "panel", "tint"):
                if contrast(theme[fore], theme[back]) < 4.5:
                    raise SystemExit(f"{name}: {fore} on {back} is below 4.5:1")
        if contrast(theme["white"], theme["primary"]) < 4.5:
            raise SystemExit(f"{name}: white on the button is below 4.5:1")


# Build everything
def main():
    check_colours()
    fonts = TOOLS / "fonts"
    f = dict(bold=Face(fonts / "plex.ttf", {"wght": 600, "wdth": 100}),
             regular=Face(fonts / "plex.ttf", {"wght": 400, "wdth": 100}),
             mono=Face(fonts / "plexmono.ttf"))
    ASSETS.mkdir(exist_ok=True)
    for old in ASSETS.glob("*.svg"):
        old.unlink()
    for phone in (False, True):
        intro(f, phone)
        for section in sections():
            banner(f, *section, phone)
        for slug, title, items in STACK:
            stack_card(f, slug, title, items, phone)
    for slug, icon, title, text, _, main_button in CONTACTS:
        contact_card(f, slug, icon, title, text, main_button)
    for i, p in enumerate(PROJECTS):
        project_card(f, p, "wide" if i == 0 else "half")
        project_card(f, p, "phone")
    projects_button(f)
    readme()
    # Icon licences
    notice = (ICONS / "LICENSE-lucide.txt").read_text(encoding="utf-8")
    (ASSETS / "ICON-CREDITS.txt").write_text(
        "Brand logos: Simple Icons (CC0 1.0). Each logo remains the trademark of its owner.\n"
        "Line icons: Lucide, licence below.\n\n" + notice, encoding="utf-8", newline="\n")
    files = list(ASSETS.glob("*.svg"))
    print(f"{len(files)} images, {sum(x.stat().st_size for x in files) // 1024} KB, {len(PROJECTS)} projects")


if __name__ == "__main__":
    main()
