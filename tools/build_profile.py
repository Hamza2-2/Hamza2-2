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
EMAIL = "hamzaafzal.contact@gmail.com"

# Light colours
C = dict(page="#f7f8fc", card="#ffffff", line="#e3e7f0", ink="#1f2433", body="#4b5468", muted="#667085",
         primary="#4f46e5")

# Accent colour and soft tint for each area
ACCENTS = {
    "indigo": ("#4338ca", "#eef0ff"),
    "violet": ("#6d28d9", "#f3edff"),
    "teal": ("#0f766e", "#e6f6f4"),
    "amber": ("#9a4a06", "#fff3e4"),
}

# Image widths: three cards or two fill the same 836px row
CARD_WIDTH = 276
WIDE_WIDTH = 416
STACK_WIDTH = 416
ROW_WIDTH = 836

# Phone image width, and the side margin that lines it up with the cards
PHONE_WIDTH = 293
PHONE_EDGE = 8.5

# Introduction
ROLE = "Machine learning and software engineering"
OPEN_TO = "Open to software engineering and ML research roles"
LOCATION = "Islamabad, Pakistan"

# Contact cards: file name, icon, title, text, link, accent
CONTACTS = [
    ("email", "si:gmail", "Email", EMAIL, f"mailto:{EMAIL}", "indigo"),
    ("linkedin", "si:linkedin", "LinkedIn", "in/hamza-afzal-754856253",
     "https://www.linkedin.com/in/hamza-afzal-754856253/", "indigo"),
    ("portfolio", "lu:globe", "Portfolio", "hamza2-2.github.io", "https://hamza2-2.github.io", "indigo"),
]

# Tech stack: file name, title, accent, icons
STACK = [
    ("languages", "Languages", "indigo", [
        ("si:python", "Python"), ("si:cplusplus", "C++"), ("si:openjdk", "Java"), ("si:dart", "Dart"),
        ("si:javascript", "JavaScript"), ("si:html5", "HTML5"), ("si:css3", "CSS3")]),
    ("ai", "AI and data", "violet", [
        ("si:pytorch", "PyTorch"), ("si:tensorflow", "TensorFlow"), ("si:keras", "Keras"),
        ("si:scikitlearn", "scikit-learn"), ("si:opencv", "OpenCV"), ("si:numpy", "NumPy"),
        ("si:pandas", "pandas"), ("si:spacy", "spaCy")]),
    ("web", "Web and mobile", "teal", [
        ("si:react", "React"), ("si:vite", "Vite"), ("si:tailwindcss", "Tailwind"),
        ("si:nodedotjs", "Node.js"), ("si:express", "Express"), ("si:flask", "Flask"),
        ("si:django", "Django"), ("si:flutter", "Flutter")]),
    ("tools", "Data and tools", "amber", [
        ("si:mongodb", "MongoDB"), ("si:mysql", "MySQL"), ("si:git", "Git"), ("si:jupyter", "Jupyter"),
        ("si:arduino", "Arduino"), ("si:espressif", "ESP8266"), ("si:cisco", "Cisco")]),
]

# Project sections: id, title, accent, icon
GROUPS = [
    ("ai", "AI and security", "indigo", "brain-circuit"),
    ("apps", "Web and mobile", "teal", "smartphone"),
    ("systems", "Systems, hardware and games", "amber", "cpu"),
]

# Projects
PY = ("si:python", "Python")
PROJECTS = [
    # AI and security
    dict(slug="digital-twin", group="ai", icon="radar", title="Semantic-Aware Digital Twin",
         repo="Semantic-Aware-Digital-Twin-Through-Mutli-Modal-Scene-Classificaiton-and-Event-Detection",
         text="Spots emergencies in city video and sound and maps them. Accuracy: 94% video, 88.13% audio.",
         tech=[("si:flutter", "Flutter"), ("si:pytorch", "PyTorch"), ("si:flask", "Flask")]),
    dict(slug="llm-gateway", group="ai", icon="shield-check", title="LLM Security Gateway",
         repo="LLM-Security-Gateway",
         text="Checks AI prompts for attacks and private data, then allows, masks or blocks them.",
         tech=[PY, ("lu:shield-check", "Presidio"), ("si:flask", "Flask")]),
    dict(slug="electricity-theft", group="ai", icon="zap", title="Electricity Theft Detection",
         repo="Electricity-Theft-Detection-ANN-FL",
         text="Grades how suspicious a customer's electricity use looks and explains why.",
         tech=[("si:pytorch", "PyTorch"), ("si:scikitlearn", "scikit-learn"), PY]),
    dict(slug="taste-ai", group="ai", icon="chef-hat", title="Taste AI",
         repo="Taste-AI-Smart-Food-Recommendation-Flutter-Application",
         text="A recipe app that suggests dishes from your ingredients, tastes or nutrition targets.",
         tech=[("si:flutter", "Flutter"), ("si:django", "Django"), ("si:scikitlearn", "scikit-learn")]),
    dict(slug="image-captioning", group="ai", icon="captions", title="Image Captioning",
         repo="Image-Caption-Generation-AI",
         text="Writes a short sentence that describes what a picture shows.",
         tech=[("si:tensorflow", "TensorFlow"), ("si:keras", "Keras"), PY]),
    dict(slug="emotion-recognition", group="ai", icon="smile", title="Emotion Recognition",
         repo="Emotion-Classification-AI",
         text="Reads seven facial emotions from a webcam or a photo.",
         tech=[("si:tensorflow", "TensorFlow"), ("si:opencv", "OpenCV"), PY]),
    dict(slug="spam-filter", group="ai", icon="mail", title="SMS Spam Filter", repo="Spam-Classification",
         text="Sorts text messages into spam and genuine ones. Accuracy: 97%.",
         tech=[("si:scikitlearn", "scikit-learn"), ("si:pandas", "pandas"), PY]),
    dict(slug="roman-urdu", group="ai", icon="flag", title="Roman Urdu Threat Flagging",
         repo="Threat-Detection-in-Roman-Urdu-from-YouTube-and-Reddit-Comments",
         text="Uses keywords to flag threats in YouTube and Reddit comments written in Roman Urdu.",
         tech=[PY, ("si:pandas", "pandas"), ("si:reddit", "Reddit API")]),
    # Web and mobile
    dict(slug="coffee-store", group="apps", icon="coffee", title="Sattar Baksh Café",
         repo="Sattar-Baksh-Cafe-and-Barista",
         text="A coffee shop website with a cart, wishlist, guest checkout and an admin dashboard.",
         tech=[("si:react", "React"), ("si:express", "Express"), ("lu:database", "MySQL")]),
    dict(slug="flutter-apps", group="apps", icon="smartphone", title="Flutter Practice Apps",
         repo="Mobile-Application-Development-MAD",
         text="Fifteen small mobile apps built to practise layouts, input, gestures and animation.",
         tech=[("si:flutter", "Flutter"), ("si:dart", "Dart")]),
    # Systems, hardware and games
    dict(slug="compiler", group="systems", icon="braces", title="Classroom Language Compiler",
         repo="Compiler-Construction-Classroom-Language-CL",
         text="Parses a teaching language, checks its meaning and produces intermediate code.",
         tech=[("si:openjdk", "Java"), ("lu:braces", "JavaCC")]),
    dict(slug="campus-network", group="systems", icon="network", title="Campus Network Design",
         repo="College-Centric-Proprietary-Network",
         text="A simulated college network that joins two routing protocols, with DHCP and DNS.",
         tech=[("lu:router", "Packet Tracer"), ("lu:network", "DHCP"), ("lu:globe", "DNS")]),
    dict(slug="smart-locker", group="systems", icon="lock", title="Smart Locker",
         repo="SecureSmart-Locker-IoT-Enabled-Security-System-with-Web-Interface-Digital-Logic-Design-DLD",
         text="A locker you open by keypad or web page, with a buzzer alarm for wrong codes.",
         tech=[("si:arduino", "Arduino"), ("si:espressif", "ESP8266"), ("si:cplusplus", "C++")]),
    dict(slug="java-sockets", group="systems", icon="cable", title="Java Socket Messaging",
         repo="java-socket-client-server",
         text="A client sends messages to a server over TCP and receives a reply for each one.",
         tech=[("si:openjdk", "Java"), ("lu:cable", "Sockets")]),
    dict(slug="wordscapes", group="systems", icon="puzzle", title="Wordscapes", repo="Wordscapes",
         text="A terminal word puzzle where you build dictionary words from shuffled letters.",
         tech=[("si:cplusplus", "C++")]),
    dict(slug="pokemon-battle", group="systems", icon="swords", title="Pokémon Battle", repo="Pokemon-Game",
         text="Turn-based battles in the terminal, against a friend or the computer.",
         tech=[("si:cplusplus", "C++")]),
]

# Brand colours
BRAND = {"python": "#3776AB", "cplusplus": "#00599C", "openjdk": "#E76F00", "dart": "#0175C2",
         "javascript": "#C9A800", "html5": "#E34F26", "css3": "#1572B6", "pytorch": "#EE4C2C",
         "tensorflow": "#FF6F00", "keras": "#D00000", "scikitlearn": "#E8870E", "opencv": "#5C3EE8",
         "numpy": "#4D77CF", "pandas": "#150458", "spacy": "#09A3D5", "react": "#0A9FC4",
         "vite": "#646CFF", "tailwindcss": "#0891B2", "nodedotjs": "#3C873A", "express": "#303030",
         "flask": "#303030", "django": "#0C4B33", "flutter": "#02569B", "mongodb": "#3F8F3F",
         "mysql": "#4479A1", "git": "#F05032", "jupyter": "#E46E2E", "arduino": "#00878F",
         "espressif": "#E7352C", "cisco": "#1BA0D7", "reddit": "#FF4500", "gmail": "#EA4335",
         "linkedin": "#0A66C2", "github": "#1f2433"}

# Short animations that finish within five seconds
STYLE = (
    "@keyframes grow{0%,100%{transform:scaleX(1)}35%{transform:scaleX(.3)}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 2s ease-in-out .4s 2}"
    "@keyframes lift{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}"
    ".lift{animation:lift 1.1s ease-in-out 2 both}"
    "@keyframes nudge{0%,100%{transform:translate(0,0)}50%{transform:translate(3px,-3px)}}"
    ".nudge{animation:nudge 1.1s ease-in-out .6s 3}"
    "@keyframes drift{from{transform:translate(-30px,10px)}to{transform:translate(0,0)}}"
    ".drift{animation:drift 4.5s cubic-bezier(.2,.7,.2,1) both}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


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


# Logo colour that stays visible on white
def brand_colour(name):
    colour = BRAND[name].lower()
    for _ in range(12):
        if contrast(colour, C["card"]) >= 3:
            break
        colour = mix(colour, C["ink"], 0.12)
    return colour


# Font loading and measuring
class Face:
    def __init__(self, path, axes):
        font = TTFont(path)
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
        self.parts = []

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
        self.add(f'<path fill="{C.get(colour, colour)}" d="{pen.getCommands()}"/>')
        return width

    def rect(self, x, y, w, h, fill="card", stroke=None, rx=12, extra=""):
        line = f' stroke="{C.get(stroke, stroke)}"' if stroke else ""
        self.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{rx}" '
                 f'fill="{C.get(fill, fill)}"{line}{extra}/>')

    # White card with a soft shadow
    def card(self, x, y, w, h):
        self.rect(x, y + 2, w, h, C["ink"], rx=14, extra=' opacity="0.05"')
        self.rect(x, y, w, h, "card", "line", rx=14)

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
            fill = C.get(colour, colour) if colour else brand_colour(name)
            body = "".join(f'<path d="{d}"/>' for d in paths)
            self.add(f'<g transform="translate({num(x + left)} {num(y + top)}) scale({scale:.3f})" '
                     f'fill="{fill}">{body}</g>')
        else:
            body = " ".join(re.search(r"<svg[^>]*>(.*)</svg>", source, re.S).group(1).split())
            stroke = C.get(colour, colour) if colour else C["primary"]
            self.add(f'<g transform="translate({num(x)} {num(y)}) scale({scale:.3f})" fill="none" '
                     f'stroke="{stroke}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{body}</g>')

    def save(self, name):
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-label={quoteattr(self.label)}>'
            f"<title>{escape(self.label)}</title><style>{STYLE}</style>"
            + "".join(self.parts)
            + "</svg>\n"
        )
        ET.fromstring(svg)
        (ASSETS / name).write_text(svg, encoding="utf-8", newline="\n")


# Alt text
def tech_list(tech):
    return ", ".join(label for _, label in tech)


def project_alt(p):
    return f"{p['title']}. {p['text']} Built with {tech_list(p['tech'])}. View code."


INTRO_ALT = f"{ROLE}. {OPEN_TO}. {LOCATION}."


# Map pin and city, centred on x
def location_line(c, f, x, baseline, size):
    width = f["regular"].width(LOCATION, size) + size + 5
    c.icon("lu:map-pin", x - width / 2, baseline - size + 1, size, ACCENTS["teal"][0])
    c.text(f["regular"], LOCATION, x - width / 2 + size + 5, baseline, size, "body")


# Introduction banner
def intro(f, phone):
    width = PHONE_WIDTH if phone else ROW_WIDTH
    height = 156 if phone else 124
    edge = PHONE_EDGE if phone else 0
    left, inner, mid = 3 + edge, width - 6 - 2 * edge, width / 2
    c = Canvas(width, height, INTRO_ALT)
    c.add(f'<defs><linearGradient id="wash" x1="0" x2="1" y1="0" y2="1">'
          f'<stop offset="0" stop-color="{ACCENTS["indigo"][1]}"/><stop offset="0.55" stop-color="#ffffff"/>'
          f'<stop offset="1" stop-color="{ACCENTS["teal"][1]}"/></linearGradient>'
          f'<clipPath id="frame"><rect x="{num(left)}" y="3" width="{num(inner)}" height="{height - 6}" rx="16"/>'
          f'</clipPath></defs>')
    c.rect(left, 3, inner, height - 6, "url(#wash)", "line", rx=16)
    c.add('<g clip-path="url(#frame)">')
    for cx, cy, r, colour, delay in ((left + 36, 18, 52, "#c7ccff", 0), (left + inner - 40, height - 12, 62,
                                     "#b8ebe3", .2), (left + inner * 0.8, 6, 30, "#ffe0b8", .35)):
        c.add(f'<g class="drift" style="animation-delay:{delay}s"><circle cx="{num(cx)}" cy="{num(cy)}" r="{r}" '
              f'fill="{colour}" opacity="0.5"/></g>')
    c.add("</g>")
    if phone:
        y = 36
        for line in f["bold"].wrap(ROLE, 17, 240):
            c.text(f["bold"], line, mid, y, 17, "ink", "middle", 244)
            y += 23
        c.rect(mid - 28, y - 12, 56, 3, "primary", rx=1.5, extra=' class="grow"')
        y += 8
        for line in f["regular"].wrap(OPEN_TO, 12.5, 240):
            c.text(f["regular"], line, mid, y, 12.5, "body", "middle", 244)
            y += 18
        location_line(c, f, mid, y + 9, 12.5)
    else:
        c.text(f["bold"], ROLE, mid, 49, 25, "ink", "middle", 760)
        c.rect(mid - 44, 62, 88, 3.5, "primary", rx=1.75, extra=' class="grow"')
        open_width = f["regular"].width(OPEN_TO, 14)
        total = open_width + 44 + f["regular"].width(LOCATION, 14)
        c.text(f["regular"], OPEN_TO, mid - total / 2, 93, 14, "body")
        location_line(c, f, mid + total / 2 - (total - open_width - 20) / 2, 93, 14)
    c.save(f"intro{'-phone' if phone else ''}.svg")


# Contact card
def contact_card(f, slug, icon, title, text, accent):
    c = Canvas(CARD_WIDTH, 62, f"{title}: {text}")
    c.card(3, 3, 270, 54)
    c.rect(13, 13, 34, 34, ACCENTS[accent][1], rx=10)
    c.icon(icon, 21, 21, 18, None if icon.startswith("si:") else ACCENTS[accent][0])
    c.text(f["bold"], title, 58, 27, 13, "ink")
    c.text(f["regular"], text, 58, 45, 11.5, "body", limit=190)
    c.add('<g class="nudge">')
    c.icon("lu:arrow-up-right", 249, 13, 14, ACCENTS[accent][0])
    c.add("</g>")
    c.save(f"contact-{slug}.svg")


# Section banner
def banner(f, slug, title, note, accent, icon, phone):
    fg, tint = ACCENTS[accent]
    width = PHONE_WIDTH if phone else ROW_WIDTH
    edge = PHONE_EDGE if phone else 0
    left, inner = 3 + edge, width - 6 - 2 * edge
    height = 64 if phone else 62
    c = Canvas(width, height, title)
    c.rect(left, 3, inner, height - 6, tint, rx=14)
    c.rect(left, 15, 4, height - 30, fg, rx=2)
    c.rect(left + 16, height / 2 - 17, 34, 34, "card", rx=10)
    c.icon(f"lu:{icon}", left + 24, height / 2 - 9, 18, fg)
    if phone:
        lines = f["bold"].wrap(title, 14, inner - 72)
        top = height / 2 + (5 if len(lines) == 1 else -4)
        for i, line in enumerate(lines):
            c.text(f["bold"], line, left + 60, top + i * 17, 14, fg, limit=inner - 68)
    else:
        c.text(f["bold"], title, left + 62, height / 2 + 6, 17, fg)
        c.text(f["regular"], note, left + inner - 18, height / 2 + 5, 12.5, "body", "end", 360)
    c.save(f"banner-{slug}{'-phone' if phone else ''}.svg")


# Tech stack card, one per category
def stack_card(f, slug, title, accent, items, phone):
    fg, tint = ACCENTS[accent]
    if phone:
        width, edge, tile_h, icon, label, gap = PHONE_WIDTH, PHONE_EDGE, 68, 30, 10.5, 5
    else:
        width, edge, tile_h, icon, label, gap = STACK_WIDTH, 0, 88, 40, 12.5, 8
    rows = (len(items) + 3) // 4
    height = 56 + rows * (tile_h + gap) - gap + 15
    left, inner = 3 + edge, width - 6 - 2 * edge
    side = 10 if phone else 14
    tile_w = (inner - 2 * side - 3 * gap) / 4
    c = Canvas(width, height, f"{title}: {tech_list(items)}")
    c.card(left, 3, inner, height - 8)
    c.add(f'<path d="M{num(left + .5)} 17 a13.5 13.5 0 0 1 13.5 -13.5 h{num(inner - 28)} a13.5 13.5 0 0 1 '
          f'13.5 13.5 v27 h-{num(inner - 1)} z" fill="{tint}"/>')
    c.text(f["bold"], title, left + side + 2, 29, 13.5 if phone else 15, fg)
    c.rect(left + inner - side - 34, 22, 34, 3.5, fg, rx=1.75, extra=' class="grow"')
    for i, (key, name) in enumerate(items):
        row, column = divmod(i, 4)
        in_row = min(4, len(items) - row * 4)
        start = left + side + (4 - in_row) * (tile_w + gap) / 2
        x = start + column * (tile_w + gap)
        top = 53 + row * (tile_h + gap)
        c.rect(x, top, tile_w, tile_h, "card", "line", rx=11)
        c.add(f'<g class="lift" style="animation-delay:{0.3 + i * 0.22:.2f}s">')
        c.icon(key, x + tile_w / 2 - icon / 2, top + (10 if phone else 14), icon, wide=icon * 1.45)
        c.add("</g>")
        c.text(f["regular"], name, x + tile_w / 2, top + tile_h - (11 if phone else 14), label, "body",
               "middle", tile_w - 2)
    c.save(f"stack-{slug}{'-phone' if phone else ''}.svg")


# Cards that fill a row of two instead of three
def wide_cards():
    wide = set()
    for group, *_ in GROUPS:
        members = [p["slug"] for p in PROJECTS if p["group"] == group]
        extra = len(members) % 3
        if extra == 2:
            wide.update(members[-2:])
        elif extra == 1 and len(members) > 3:
            wide.update(members[-4:])
    return wide


# Project card: narrow (three per row), wide (two per row) or wide on a phone
def project_card(f, p, wide=False, phone=False):
    accent = next(a for g, _, a, _ in GROUPS if g == p["group"])
    fg, tint = ACCENTS[accent]
    width = PHONE_WIDTH if phone else WIDE_WIDTH if wide else CARD_WIDTH
    edge = PHONE_EDGE if phone else 0
    left = 3 + edge
    inner = width - 6 - 2 * edge
    right = left + inner
    c = Canvas(width, 158, project_alt(p))
    c.card(left, 3, inner, 150)
    c.rect(left + 14, 3, inner - 28, 3.5, fg, rx=1.75, extra=' class="grow"')
    c.rect(left + 11, 17, 34, 34, tint, rx=10)
    c.icon(f"lu:{p['icon']}", left + 19, 25, 18, fg)
    title = f["bold"].wrap(p["title"], 13, inner - 84)
    if len(title) > 2:
        raise SystemExit(f"{p['slug']}: title is too long")
    for i, line in enumerate(title):
        c.text(f["bold"], line, left + 55, (39 if len(title) == 1 else 31) + i * 16, 13, "ink", limit=inner - 80)
    c.add('<g class="nudge">')
    c.icon("lu:arrow-up-right", right - 23, 15, 14, fg)
    c.add("</g>")
    lines = f["regular"].wrap(p["text"], 12, inner - 26)
    if len(lines) > 3:
        raise SystemExit(f"{p['slug']}: description needs {len(lines)} lines, limit 3")
    for i, line in enumerate(lines):
        c.text(f["regular"], line, left + 11, 72 + i * 18, 12, "body", limit=inner - 22)
    c.rect(left + 11, 120, inner - 22, 1, "line", rx=0)
    x = left + 11
    for icon, label in p["tech"]:
        c.icon(icon, x, 131, 12, fg if icon.startswith("lu:") else None)
        x += 16 + c.text(f["regular"], label, x + 16, 141, 11, "ink") + 12
    if x - 12 > right - 9:
        raise SystemExit(f"{p['slug']}: technology names are too wide ({x - 12:.0f}px)")
    c.save(f"project-{p['slug']}{'-phone' if phone else ''}.svg")


# Section list: id, title, note, accent, icon
def sections():
    tools = sum(len(items) for *_, items in STACK)
    out = [("stack", "Tech stack", f"{tools} languages and tools used in these projects", "violet", "layers")]
    for group, title, accent, icon in GROUPS:
        count = sum(p["group"] == group for p in PROJECTS)
        out.append((group, title, f"{count} projects", accent, icon))
    return out


# README helpers
def image(name, width, alt):
    return f'<img src="{RAW}{name}.svg" width="{width}" alt="{html.escape(alt, quote=True)}">'


def picture(name, width, alt):
    source = f'<source media="(max-width: 600px)" srcset="{RAW}{name}-phone.svg">'
    return f"<picture>{source}{image(name, width, alt)}</picture>"


def link(href, inner):
    return f'<a href="{html.escape(href, quote=True)}">{inner}</a>'


def row(items):
    return '<p align="center">\n' + "\n".join(items) + "\n</p>"


def heading(slug, title):
    return f'<h3 align="center">{picture(f"banner-{slug}", ROW_WIDTH, title)}</h3>'


def readme():
    blocks = ["<!-- Introduction -->", row([picture("intro", ROW_WIDTH, INTRO_ALT)])]
    blocks += ["<!-- Contact -->", row([link(href, image(f"contact-{slug}", CARD_WIDTH, f"{title}: {text}"))
                                        for slug, _, title, text, href, _ in CONTACTS])]
    wide = wide_cards()
    for slug, title, *_ in sections():
        if slug == "stack":
            blocks += ["<!-- Tech stack -->", heading(slug, title),
                       row([picture(f"stack-{s}", STACK_WIDTH, f"{t}: {tech_list(items)}")
                            for s, t, _, items in STACK])]
            continue
        cards = []
        for p in (p for p in PROJECTS if p["group"] == slug):
            build = picture if p["slug"] in wide else image
            size = WIDE_WIDTH if p["slug"] in wide else CARD_WIDTH
            cards.append(link(f"{GITHUB}/{p['repo']}", build(f"project-{p['slug']}", size, project_alt(p))))
        blocks += [f"<!-- Projects: {title} -->", heading(slug, title), row(cards)]
    (ROOT / "README.md").write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")


# Build everything
def main():
    for name in ("ink", "body", "muted", "primary"):
        for background in ("card", "page"):
            if contrast(C[name], C[background]) < 4.5:
                raise SystemExit(f"{name} on {background} is below 4.5:1")
    for accent, (fg, tint) in ACCENTS.items():
        for back in (tint, C["card"]):
            if contrast(fg, back) < 4.5 or contrast(C["body"], back) < 4.5:
                raise SystemExit(f"accent {accent} is below 4.5:1")
    fonts = TOOLS / "fonts"
    f = dict(bold=Face(fonts / "plex.ttf", {"wght": 600, "wdth": 100}),
             regular=Face(fonts / "plex.ttf", {"wght": 400, "wdth": 100}))
    ASSETS.mkdir(exist_ok=True)
    for old in ASSETS.glob("*.svg"):
        old.unlink()
    wide = wide_cards()
    for phone in (False, True):
        intro(f, phone)
        for section in sections():
            banner(f, *section, phone)
        for slug, title, accent, items in STACK:
            stack_card(f, slug, title, accent, items, phone)
    for slug, icon, title, text, _, accent in CONTACTS:
        contact_card(f, slug, icon, title, text, accent)
    for p in PROJECTS:
        project_card(f, p, wide=p["slug"] in wide)
        if p["slug"] in wide:
            project_card(f, p, wide=True, phone=True)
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
