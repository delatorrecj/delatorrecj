"""Draw the README panels as SVG.

GitHub blocks web fonts inside README images, so all text is converted to
outlines. Edit the copy below, then run:

    pip install fonttools brotli
    python scripts/build_assets.py MANROPE.woff2 CRIMSON_PRO.woff2

Both fonts are the variable Latin files from Google Fonts.
"""
import re
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets" / "brand"
NAVY, DEEP, COPPER, SAND, PEARL, MIST = (
    "#001D51", "#000F2E", "#A56632", "#D4A46F", "#F4F4F1", "#C5CEDF")

FONT_FILES = {"sans": sys.argv[1], "serif": sys.argv[2]}
_fonts = {}


def glyphs(family, weight):
    key = (family, weight)
    if key not in _fonts:
        font = TTFont(FONT_FILES[family])
        _fonts[key] = (font, font.getGlyphSet(location={"wght": weight}), font.getBestCmap())
    return _fonts[key]


def measure(s, size, family="sans", weight=500, track=0):
    font, gs, cmap = glyphs(family, weight)
    scale = size / font["head"].unitsPerEm
    return sum(gs[cmap[ord(c)]].width * scale + track for c in s) - track


def text(x, y, s, size, fill, family="sans", weight=500, track=0, anchor="start", attrs=""):
    font, gs, cmap = glyphs(family, weight)
    scale = size / font["head"].unitsPerEm
    if anchor == "middle":
        x -= measure(s, size, family, weight, track) / 2
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += g.width * scale + track
    return f'<path {attrs} fill="{fill}" d="{pen.getCommands()}"/>'


def wrap(s, width, size, **kw):
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and measure(trial, size, **kw) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def svg(name, w, h, title, body, css=""):
    motion = ("@media (prefers-reduced-motion: reduce){*{animation:none!important}}" if css else "")
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{title}</title><style>{css}{motion}</style>"
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#06296A"/>'
        f'<stop offset=".55" stop-color="{NAVY}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>'
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="28"/></clipPath></defs>'
        f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/>{body}</g>'
        f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="26.5" fill="none" stroke="{SAND}" '
        f'stroke-opacity=".38" stroke-width="3"/></svg>\n',
        encoding="utf-8")


def monogram():
    source = (OUT / "monogram.svg").read_text(encoding="utf-8")
    return "".join(re.findall(r"<rect[^>]*/>", source))


def hero():
    words = ["AI products", "Ventures", "Communities"]
    folds = "".join(
        f'<path d="M-300 {y} C 200 {y-150}, 500 {y+190}, 900 {y+20} S 1400 {y-60}, 1600 {y+90}" '
        f'stroke="#2C5FC4" stroke-opacity="{o}" stroke-width="{sw}" fill="none"/>'
        for y, sw, o in [(60, 70, .16), (210, 46, .13), (360, 84, .15), (500, 50, .12)])
    body = (
        f'<g class="silk">{folds}</g>'
        f'<g class="mark" transform="translate(96 136) scale(.44)">{monogram()}</g>'
        + text(206, 414, "DELA TORRE", 46, PEARL, "serif", 500, 2, "middle")
        + text(410, 136, "STELLARPH PH100, 2026", 25, SAND, weight=700, track=4)
        + text(410, 226, "I build things that", 78, PEARL, "serif", 600, -1)
        + text(410, 308, "bring ideas to life", 78, SAND, "serif", 600, -1)
        + f'<rect class="rule" x="412" y="346" width="150" height="4" fill="{COPPER}"/>'
        + "".join(text(410, 410, w, 36, PEARL, weight=500, attrs=f'class="word w{i}"')
                  for i, w in enumerate(words)))
    svg("hero.svg", 1200, 520, "Dela Torre. I build things that bring ideas to life.", body, """
.silk{animation:silk 18s ease-in-out infinite alternate}
@keyframes silk{to{transform:translate(90px,-46px)}}
.mark rect{animation:in .7s ease-out both}
@keyframes in{from{opacity:0}}
.rule{transform-origin:412px 0;animation:rule 9s ease-in-out infinite}
@keyframes rule{0%,100%{transform:scaleX(1)}50%{transform:scaleX(2.2)}}
.word{opacity:0;animation:word 9s infinite}.w0{opacity:1}
.w1{animation-delay:3s}.w2{animation-delay:6s}
@keyframes word{0%{opacity:0}5%,30%{opacity:1}35%,100%{opacity:0}}""")


def impact():
    items = [("10", "hackathon titles"), ("1,600+", "GDG PUP community"), ("PH100", "StellarPH 2026")]
    body = ""
    for i, (figure, label) in enumerate(items):
        cx = 200 + i * 400
        body += text(cx, 112, figure, 84, PEARL, "serif", 600, -1, "middle")
        body += text(cx, 164, label, 29, SAND, weight=600, anchor="middle")
        if i:
            body += f'<rect x="{i*400-1}" y="48" width="2" height="118" fill="{SAND}" opacity=".35"/>'
    svg("impact.svg", 1200, 214, "10 hackathon titles, 1,600+ GDG PUP community, StellarPH PH100 2026", body)


def button(name, label, primary=False):
    fill = f'<rect width="380" height="96" fill="{COPPER}"/>' if primary else ""
    svg(name, 380, 96, label, fill + text(190, 60, label, 33, "#FFFFFF", weight=700, anchor="middle"))


def dot(x, y, r, cls="", delay=0, fill=SAND):
    return f'<circle class="{cls}" style="animation-delay:{delay:.2f}s" cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def motif_matrix():
    return "".join(dot(430 + c * 28, 56 + r * 28, 7, "p", (c + r) * .22) for r in range(5) for c in range(5))


def motif_archon():
    lines = "".join(
        f'<path class="f" style="animation-delay:{i*.3}s" d="M424 {58+i*36} C 480 {58+i*36}, 480 112, 530 112" '
        f'fill="none" stroke="{SAND}" stroke-width="4" stroke-dasharray="10 8"/>' + dot(424, 58 + i * 36, 9)
        for i in range(4))
    return lines + dot(534, 112, 17, fill=PEARL)


def motif_mate():
    return "".join(
        f'<rect class="p" style="animation-delay:{(r*4+c)*.2:.1f}s" x="{420+c*34}" y="{54+r*34}" '
        f'width="26" height="26" rx="6" fill="{SAND}"/>' for r in range(4) for c in range(4))


def motif_drowzi():
    return (f'<circle cx="486" cy="112" r="56" fill="none" stroke="{SAND}" stroke-opacity=".28" stroke-width="10"/>'
            f'<circle class="r" cx="486" cy="112" r="56" fill="none" stroke="{SAND}" stroke-width="10" '
            f'stroke-linecap="round" stroke-dasharray="352" stroke-dashoffset="88" transform="rotate(-90 486 112)"/>'
            f'<path d="M486 82 V112 L506 126" fill="none" stroke="{PEARL}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')


CARD_CSS = """
.p{animation:p 3.2s ease-in-out infinite}@keyframes p{0%,100%{opacity:.3}50%{opacity:1}}
.f{animation:f 1.6s linear infinite}@keyframes f{to{stroke-dashoffset:-36}}
.r{animation:r 6s ease-in-out infinite}@keyframes r{0%{stroke-dashoffset:352}70%,100%{stroke-dashoffset:0}}"""


def card(name, title, award, line, motif):
    body = motif() + text(44, 104, title, 62, PEARL, "serif", 600, -1)
    y = 158
    for part in wrap(award, 340, 27, weight=700):
        body += text(44, y, part, 27, SAND, weight=700)
        y += 36
    lines = wrap(line, 500, 31)
    for i, part in enumerate(lines):
        body += text(44, 334 - (len(lines) - 1 - i) * 42, part, 31, MIST)
    svg(name, 590, 376, f"{title}. {award}. {line}", body, CARD_CSS)


hero()
impact()
button("btn-portfolio.svg", "See my work", primary=True)
button("btn-call.svg", "Book a call")
button("btn-linkedin.svg", "LinkedIn")
card("card-matrix.svg", "MATRIX", "Most Innovative AI, ASEAN AI Hackathon",
     "Tests a city project before anyone pours concrete", motif_matrix)
card("card-archon.svg", "Archon", "1st place, KPMG",
     "One agent closes the case across four school offices", motif_archon)
card("card-mate.svg", "Mate", "1st place, KPMG",
     "Reads the syllabus and never makes up a deadline", motif_mate)
card("card-drowzi.svg", "Drowzi", "1st place, Cursor Manila",
     "An alarm that stays on until you are really up", motif_drowzi)
