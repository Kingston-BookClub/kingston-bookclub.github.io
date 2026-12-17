#!/usr/bin/env python3
"""
Generates the decorative SVG artwork of the site from one palette.

Motifs are Achaemenid (Persepolis / Susa glazed brick): the 12-petal rosette,
the lotus-and-bud frieze, rosette bands and stepped crenellations, plus the
glazed hexagonal tile wall from the club's reference photo.

Usage:  python3 _tools/ornaments.py        (writes into assets/img/)

Edit PALETTE below and re-run to re-colour every ornament at once.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "img"

PALETTE = {
    "turq":       "#2ab0ab",   # glazed tile turquoise (slightly green)
    "turq_light": "#9fdccf",
    "jade":       "#2e8b6e",   # green accent
    "green":      "#0f4a40",   # deep Persian green
    "green_night": "#0a3530",
    "ivory":      "#fbf7ec",
    "gold":       "#c9a14a",
    "gold_light": "#e6c878",
    "gold_deep":  "#8f6c27",
    "lapis":      "#1d3270",   # used sparingly
    "terra":      "#a0603f",
    "grout":      "#b7e3d8",
}
P = PALETTE


# ------------------------------------------------------------------ helpers --
def n(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pt(r, deg):
    a = math.radians(deg - 90)
    return (r * math.cos(a), r * math.sin(a))


def xy(p):
    return f"{n(p[0])},{n(p[1])}"


def point_star(points, r_out, r_in, rot=0.0):
    pts = [pt(r_out if i % 2 == 0 else r_in, rot + i * 180 / points) for i in range(points * 2)]
    return "M" + " L".join(xy(p) for p in pts) + "Z"


def scallop(lobes, r_valley, r_arc, rot=0.0):
    d = ["M" + xy(pt(r_valley, rot))]
    for i in range(1, lobes + 1):
        d.append(f"A{n(r_arc)},{n(r_arc)} 0 0 1 {xy(pt(r_valley, rot + i * 360 / lobes))}")
    return "".join(d) + "Z"


def petal(r1, r2, w):
    """Achaemenid rosette petal pointing up (-y): narrow at r1, round tip at r2."""
    L = r2 - r1
    return (f"M0,{n(-r1)} C{n(w * .25)},{n(-(r1 + L * .3))} {n(w)},{n(-(r1 + L * .5))} {n(w * .96)},{n(-(r1 + L * .78))} "
            f"C{n(w * .9)},{n(-(r2 + L * .04))} {n(-w * .9)},{n(-(r2 + L * .04))} {n(-w * .96)},{n(-(r1 + L * .78))} "
            f"C{n(-w)},{n(-(r1 + L * .5))} {n(-w * .25)},{n(-(r1 + L * .3))} 0,{n(-r1)}Z")


def leaf(r1, r2, w):
    """Pointed leaf (both ends sharp)."""
    L = r2 - r1
    return (f"M0,{n(-r1)} C{n(w)},{n(-(r1 + L * .3))} {n(w * .7)},{n(-(r1 + L * .8))} 0,{n(-r2)} "
            f"C{n(-w * .7)},{n(-(r1 + L * .8))} {n(-w)},{n(-(r1 + L * .3))} 0,{n(-r1)}Z")


def ring_of(count, inner_svg, r=0, offset=0.0):
    return "".join(f'<g transform="rotate({n(offset + i * 360 / count)}) translate(0,{n(-r)})">{inner_svg}</g>'
                   for i in range(count))


def beads(count, r, rad, fill, offset=0.0):
    return "".join(
        f'<circle cx="{n(pt(r, offset + i * 360 / count)[0])}" cy="{n(pt(r, offset + i * 360 / count)[1])}" r="{rad}" fill="{fill}"/>'
        for i in range(count))


def verse_outline(text, font_file, size, r_base, where="top"):
    """
    Shape `text` with HarfBuzz and bend its outlines onto a circle of radius
    r_base (the baseline). where="top": letters stand outward along the top;
    where="bottom": letters stand upright along the bottom.
    Returns (svg path data, half-angle in degrees covered by the text).
    Needs:  pip install fonttools uharfbuzz brotli
    """
    import io
    import uharfbuzz as hb
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen

    tt = TTFont(font_file)
    tt.flavor = None
    raw = io.BytesIO()
    tt.save(raw)
    font = hb.Font(hb.Face(hb.Blob(raw.getvalue())))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = "fa"
    hb.shape(font, buf, {})
    order, glyphs = tt.getGlyphOrder(), tt.getGlyphSet()
    scale = size / tt["head"].unitsPerEm

    placed, x = [], 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):      # visual order, left to right
        placed.append((order[info.codepoint], x + pos.x_offset, pos.y_offset))
        x += pos.x_advance
    width = x

    def warp(px, py):
        s, h = (px - width / 2) * scale, py * scale
        if where == "top":
            return pt(r_base + h, math.degrees(s / r_base))
        return pt(r_base - h, 180 - math.degrees(s / r_base))

    class WarpPen(BasePen):
        def __init__(self, gs, dx, dy):
            super().__init__(gs)
            self.f, self.d = (lambda p: warp(dx + p[0], dy + p[1])), []

        def _moveTo(self, p): self.d.append("M" + xy(self.f(p)))
        def _lineTo(self, p): self.d.append("L" + xy(self.f(p)))
        def _qCurveToOne(self, a, b): self.d.append("Q" + xy(self.f(a)) + " " + xy(self.f(b)))
        def _curveToOne(self, a, b, c): self.d.append("C" + " ".join(xy(self.f(q)) for q in (a, b, c)))
        def _closePath(self): self.d.append("Z")

    d = []
    for name, gx, gy in placed:
        pen = WarpPen(glyphs, gx, gy)
        glyphs[name].draw(pen)
        d.extend(pen.d)
    return "".join(d), math.degrees(width * scale / 2 / r_base)


def write(name, body):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(body.strip() + "\n", encoding="utf-8")
    print("wrote", OUT / name)


# ------------------------------------------------- reusable motif fragments --
def rosette12(R, petal_fill, inner_fill, boss=True, line=None, sepals=True):
    """A small Achaemenid 12-petal rosette centred on 0,0."""
    line = line or P["green"]
    out = []
    if sepals:
        out.append(ring_of(12, f'<path d="{leaf(R * .3, R * .78, R * .09)}" fill="{P["gold"]}"/>', offset=15))
    out.append(ring_of(12, f'<path d="{petal(R * .22, R, R * .2)}" fill="{petal_fill}" stroke="{line}" stroke-width="{n(R * .035)}"/>'))
    if inner_fill:
        out.append(ring_of(12, f'<path d="{petal(R * .34, R * .82, R * .085)}" fill="{inner_fill}"/>'))
    if boss:
        out.append(f'<circle r="{n(R * .26)}" fill="{P["gold"]}" stroke="{line}" stroke-width="{n(R * .03)}"/>'
                   f'<circle r="{n(R * .15)}" fill="{P["ivory"]}"/><circle r="{n(R * .07)}" fill="{P["gold_deep"]}"/>')
    return "".join(out)


def lotus(fill=None, fill2=None, sepal=None, line=None):
    """Open lotus flower, base at 0,0, pointing up, ~44 units tall."""
    fill = fill or P["ivory"]
    fill2 = fill2 or P["turq_light"]
    sepal = sepal or P["green"]
    line = line or P["gold_deep"]
    sw = .6
    parts = [
        f'<path d="M-2,-7 C-11,-10 -19,-20 -23,-35 C-16,-29 -9,-22 -1,-14Z" fill="{sepal}" stroke="{line}" stroke-width="{sw}"/>',
        f'<path d="M2,-7 C11,-10 19,-20 23,-35 C16,-29 9,-22 1,-14Z" fill="{sepal}" stroke="{line}" stroke-width="{sw}"/>',
    ]
    for ang, length, w, f in ((-30, 30, 4.6, fill2), (30, 30, 4.6, fill2), (-15, 36, 5, fill), (15, 36, 5, fill), (0, 41, 5.6, fill)):
        parts.append(f'<path transform="translate(0,-7) rotate({ang})" d="{petal(0, length, w)}" fill="{f}" stroke="{line}" stroke-width="{sw}"/>')
    parts.append(f'<path transform="translate(0,-7)" d="M0,-4 V-36" stroke="{P["gold"]}" stroke-width=".6"/>')
    parts.append(f'<path d="M-8,0 C-8,-6 -4,-9 0,-9 C4,-9 8,-6 8,0Z" fill="{P["gold"]}" stroke="{line}" stroke-width="{sw}"/>')
    parts.append(f'<path d="M-5,-1 C-5,-4 -2.5,-6 0,-6 C2.5,-6 5,-4 5,-1" fill="none" stroke="{line}" stroke-width=".5"/>')
    return "".join(parts)


def bud(fill=None, sepal=None, line=None, calyx=None):
    """Closed lotus bud, base at 0,0, pointing up, ~33 units tall."""
    fill = fill or P["ivory"]
    sepal = sepal or P["green"]
    line = line or P["gold_deep"]
    calyx = calyx or P["gold"]
    return (f'<path transform="translate(0,-6)" d="{petal(0, 27, 6.2)}" fill="{fill}" stroke="{line}" stroke-width=".6"/>'
            f'<path d="M0,-5 C-9,-9 -10,-21 -3,-31 C-5,-21 -4,-13 0,-7Z" fill="{sepal}" stroke="{line}" stroke-width=".6"/>'
            f'<path d="M0,-5 C9,-9 10,-21 3,-31 C5,-21 4,-13 0,-7Z" fill="{sepal}" stroke="{line}" stroke-width=".6"/>'
            f'<path d="M-7,0 C-7,-5 -3.5,-7.5 0,-7.5 C3.5,-7.5 7,-5 7,0Z" fill="{calyx}" stroke="{line}" stroke-width=".6"/>')


# --------------------------------------------------------------------------
# 1. The medallion (hero piece): rosette band, lotus-and-bud ring, rosette
# --------------------------------------------------------------------------
def open_book(w=26, h=20, page=None, line=None, cover=None, text_lines=4):
    """Open book seen from the front, centred on 0,0 (about 2w x 1.3h)."""
    page = page or "url(#page)"
    line = line or P["gold_deep"]
    cover = cover or P["gold"]
    t = h * .16                                   # curvature of the page tops
    L = (f"M0,{n(-h / 2 + t * .4)} Q{n(-w * .5)},{n(-h / 2 - t)} {n(-w)},{n(-h / 2)} "
         f"L{n(-w)},{n(h / 2)} Q{n(-w * .5)},{n(h / 2 - t)} 0,{n(h / 2 + t * .4)}Z")
    R = L.replace(f"{n(-w * .5)}", f"{n(w * .5)}").replace(f"{n(-w)},", f"{n(w)},")
    pad = w * .09
    cov = (f"M0,{n(-h / 2 + t * .4 + pad * .6)} Q{n(-w * .5)},{n(-h / 2 - t + pad)} {n(-w - pad)},{n(-h / 2 + pad * .8)} "
           f"L{n(-w - pad)},{n(h / 2 + pad)} Q{n(-w * .5)},{n(h / 2 - t + pad * 1.6)} 0,{n(h / 2 + t * .4 + pad * 1.4)}Z")
    covR = cov.replace(f"{n(-w * .5)}", f"{n(w * .5)}").replace(f"{n(-w - pad)},", f"{n(w + pad)},")
    lines = []
    for k in range(1, text_lines + 1):
        y = -h / 2 + h * k / (text_lines + 1)
        for sgn in (-1, 1):
            x1, x2 = sgn * w * .16, sgn * w * .84
            lines.append(f"M{n(x1)},{n(y + t * .25)} Q{n(sgn * w * .5)},{n(y - t * .55)} {n(x2)},{n(y + t * .1)}")
    return (f'<path d="{cov}" fill="{cover}" stroke="{line}" stroke-width=".7"/>'
            f'<path d="{covR}" fill="{cover}" stroke="{line}" stroke-width=".7"/>'
            f'<path d="{L}" fill="{page}" stroke="{line}" stroke-width=".7"/>'
            f'<path d="{R}" fill="{page}" stroke="{line}" stroke-width=".7"/>'
            f'<path d="{" ".join(lines)}" fill="none" stroke="{P["jade"]}" stroke-width="{n(h * .035)}" stroke-linecap="round" opacity=".8"/>'
            f'<path d="M0,{n(-h / 2 + t * .4)} V{n(h / 2 + t * .4)}" stroke="{line}" stroke-width=".9"/>')


def clay_tablet(seed, w=29, h=21):
    """Small cuneiform clay tablet (decorative wedges), centred on 0,0."""
    rnd = random.Random(seed)
    marks = []
    for row in range(3):
        y = -h / 2 + 4 + row * (h - 7) / 2
        x = -w / 2 + 3.2
        while x < w / 2 - 4:
            kind = rnd.random()
            if kind < .55:     # horizontal wedge
                marks.append(f"M{n(x)},{n(y - .9)} L{n(x + 3.2)},{n(y)} L{n(x)},{n(y + .9)}Z"); x += 3.9
            elif kind < .85:   # vertical wedge
                marks.append(f"M{n(x - .9)},{n(y - 1.6)} L{n(x + .9)},{n(y - 1.6)} L{n(x)},{n(y + 1.8)}Z"); x += 2.6
            else:              # angle wedge (winkelhaken)
                marks.append(f"M{n(x + 2)},{n(y - 1.4)} L{n(x)},{n(y)} L{n(x + 2)},{n(y + 1.4)}"); x += 3.2
    return (f'<rect x="{n(-w / 2)}" y="{n(-h / 2)}" width="{w}" height="{h}" rx="3.4" fill="url(#clay)" stroke="#6e4527" stroke-width=".7"/>'
            f'<path d="{" ".join(marks)}" fill="#7a4d2c" stroke="#7a4d2c" stroke-width=".35" stroke-linejoin="round"/>')


def medallion_svg(centre="rosette", band="rosettes", lotus_alt="bud",
                  verse=("توانا بود هر که دانا بود", "ز دانش دل پیر برنا بود"),
                  verse_font=("Amiri", 700, 27, 0), verse_span=50, band_flower_step=15, verse_file=None,
                  part="all",
                  cuneiform="\U000103AE\U000103A1\U000103B1\U000103A1\U000103B9 \U000103D0 "):
    """
    centre:    "rosette" (gold boss) | "book" (open book in the heart of the rosette)
    band:      "rosettes" | "verse" (Persian inscription) | "cuneiform" | "tablets"
    lotus_alt: "bud" | "book"  (what alternates with the lotus flowers)
    Text bands use <text>; convert to outlines before shipping as an <img>.
    """
    small = rosette12(14, P["ivory"], P["turq"], line=P["gold_deep"])
    if band == "rosettes":
        band_svg = ("".join(f'<g transform="translate({xy(pt(168, i * 18))})">{small}</g>' for i in range(20))
                    + beads(20, 168, 2.2, P["gold"], offset=9))
    elif band == "tablets":
        band_svg = "".join(
            f'<g transform="translate({xy(pt(168, i * 36))})">{small}</g>'
            f'<g transform="rotate({n(i * 36 + 18)}) translate(0,-168)">{clay_tablet(i)}</g>' for i in range(10))
    elif band == "verse":
        r = 168
        top = f"M{n(-r)},0 A{r},{r} 0 0 1 {r},0"
        bot = f"M{n(-r)},0 A{r},{r} 0 0 0 {r},0"     # runs left-to-right under the centre: upright text
        fam, weight, size, dy = verse_font
        outlines = None
        if verse_file:
            top_d, span_t = verse_outline(verse[0], verse_file, size, r - dy, "top")
            bot_d, span_b = verse_outline(verse[1], verse_file, size, r + dy, "bottom")
            verse_span = max(span_t, span_b)
            outlines = f'<path d="{top_d} {bot_d}" fill="{P["gold_light"]}"/>'
        # small rosettes fill the band between the two lines of verse
        free0, free1 = verse_span + 7, 180 - verse_span - 7
        count = max(1, round((free1 - free0) / band_flower_step) + 1)
        angles = [free0 + k * (free1 - free0) / (count - 1) for k in range(count)] if count > 1 else [90]
        angles += [a + 180 for a in angles]
        mid_ros = "".join(f'<g transform="translate({xy(pt(168, a))}) scale(.78)">{small}</g>' for a in angles)
        band_svg = (outlines or f'<path id="vtop" d="{top}" fill="none"/><path id="vbot" d="{bot}" fill="none"/>'
                    + "".join(
                        f'<text font-family="{fam}" font-size="{n(size)}" font-weight="{weight}" fill="{P["gold_light"]}" '
                        f'direction="rtl" dy="{n(dy)}"><textPath href="#{pid}" startOffset="50%" text-anchor="middle">{txt}</textPath></text>'
                        for pid, txt in (("vtop", verse[0]), ("vbot", verse[1]))))
        band_svg += mid_ros
    elif band == "cuneiform":
        r = 168
        circ = 2 * math.pi * r
        ring = f"M0,{-r} A{r},{r} 0 1 1 0,{r} A{r},{r} 0 1 1 0,{-r}"
        band_svg = (f'<path id="cring" d="{ring}" fill="none"/>'
                    f'<text font-family="Noto Sans Old Persian" font-size="22" fill="{P["gold_light"]}" dominant-baseline="central">'
                    f'<textPath href="#cring" textLength="{n(circ * .995)}" lengthAdjust="spacing">{cuneiform * 9}</textPath></text>')
    else:
        raise ValueError(band)

    N = 16
    base_r, dip_r = 106, 97
    garland = []
    for i in range(2 * N):
        a1, a2 = i * 360 / (2 * N), (i + 1) * 360 / (2 * N)
        garland.append(f"M{xy(pt(base_r, a1))} Q{xy(pt(dip_r, (a1 + a2) / 2))} {xy(pt(base_r, a2))}")
    garland = " ".join(garland)
    alt = (bud(fill=P["turq_light"]) if lotus_alt == "bud" else
           f'<circle cy="-3" r="3" fill="{P["gold"]}" stroke="{P["gold_deep"]}" stroke-width=".6"/>'
           f'<g transform="translate(0,-17)">{open_book(11, 15, text_lines=3)}</g>')
    flowers = "".join(
        f'<g transform="rotate({n(i * 360 / N)}) translate(0,-{base_r}) scale(.98)">{lotus()}</g>'
        f'<g transform="rotate({n((i + .5) * 360 / N)}) translate(0,-{base_r}) scale(.95)">{alt}</g>'
        for i in range(N))

    r1 = 16 if centre == "rosette" else 33
    centre_svg = (
        ring_of(12, f'<path d="{leaf(r1 + 6, 74, 7)}" fill="{P["jade"]}" stroke="{P["gold"]}" stroke-width=".7"/>', offset=15)
        + ring_of(12, f'<path d="{petal(r1, 86, 15)}" fill="url(#petal)" stroke="{P["gold_deep"]}" stroke-width=".9"/>')
        + ring_of(12, f'<path d="{petal(r1 + 10, 76, 7)}" fill="{P["turq"]}" stroke="{P["green"]}" stroke-width=".5"/>')
        + ring_of(12, f'<path d="M0,-{r1 + 14} V-70" stroke="{P["gold_light"]}" stroke-width=".7"/>')
        + ring_of(12, f'<circle cy="-80" r="1.6" fill="{P["gold_deep"]}"/>')
    )
    if centre == "rosette":
        boss = (f'<circle r="19" fill="{P["gold"]}" stroke="{P["gold_deep"]}" stroke-width="1"/>'
                f'<circle r="14.5" fill="{P["green"]}"/>'
                + beads(12, 11.5, 1.3, P["gold_light"]) +
                f'<circle r="7.5" fill="{P["ivory"]}" stroke="{P["gold"]}" stroke-width="1"/>'
                f'<circle r="3.2" fill="{P["gold"]}"/>')
    else:
        boss = (f'<circle r="36" fill="{P["gold"]}" stroke="{P["gold_deep"]}" stroke-width="1"/>'
                f'<circle r="32.5" fill="{P["green"]}"/>'
                + beads(24, 34.2, .9, P["gold_light"]) +
                f'<g transform="translate(0,1)">{open_book(23, 26)}</g>')

    svg = f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-202 -202 404 404" role="img" aria-label="Decorative Achaemenid rosette medallion">
  <defs>
    <radialGradient id="glaze" r=".62">
      <stop offset=".55" stop-color="#3cc2b6"/>
      <stop offset="1" stop-color="{P["turq"]}"/>
    </radialGradient>
    <radialGradient id="field" r=".5">
      <stop offset="0" stop-color="#14594d"/>
      <stop offset="1" stop-color="{P["green_night"]}"/>
    </radialGradient>
    <linearGradient id="petal" x2="0" y2="1">
      <stop offset="0" stop-color="#fffdf6"/>
      <stop offset="1" stop-color="#ecdcb6"/>
    </linearGradient>
    <linearGradient id="page" x2="0" y2="1">
      <stop offset="0" stop-color="#fffdf6"/>
      <stop offset="1" stop-color="#efe3c4"/>
    </linearGradient>
    <linearGradient id="clay" x2="0" y2="1">
      <stop offset="0" stop-color="#d4a777"/>
      <stop offset="1" stop-color="#b07a4c"/>
    </linearGradient>
  </defs>
  <circle r="200" fill="{P["gold"]}"/>
  <circle r="197" fill="none" stroke="{P["gold_light"]}" stroke-width="1"/>
  <circle r="194" fill="{P["green_night"]}"/>
  {beads(96, 189.5, 1.7, P["ivory"])}
  <circle r="185" fill="{P["green"]}" stroke="{P["gold"]}" stroke-width="1.2"/>
  {band_svg}
  <!--core-->
  <circle r="151" fill="{P["ivory"]}" stroke="{P["gold"]}" stroke-width="1.2"/>
  <circle r="147" fill="url(#glaze)" stroke="{P["gold_deep"]}" stroke-width=".8"/>
  <path d="{garland}" fill="none" stroke="{P["green"]}" stroke-width="3"/>
  <path d="{garland}" fill="none" stroke="{P["gold_light"]}" stroke-width="1"/>
  {flowers}
  <circle r="95" fill="{P["ivory"]}" stroke="{P["gold"]}" stroke-width="1.2"/>
  {beads(60, 92, 1.4, P["jade"])}
  <circle r="89" fill="url(#field)" stroke="{P["gold"]}" stroke-width="1"/>
  {centre_svg}
  {boss}
  <!--/core-->
</svg>'''
    head, rest = svg.split("<!--core-->")
    core, tail = rest.split("<!--/core-->")
    if part == "ring":        # static outer ring (rim, inscription band)
        return head + tail
    if part == "core":        # inner part, can rotate independently
        return head[:head.index("</defs>") + 7] + core + tail
    return head + core + tail


FONTS = Path(__file__).resolve().parent / "fonts"
# The club medallion: an open book at the heart of a 12-petal rosette, ringed by
# Ferdowsi's verse on knowledge (in Lalezar, converted to outlines).
MEDALLION = dict(centre="book", band="verse", verse_font=("Lalezar", 400, 27.2, 3.9),
                 verse_file=FONTS / "lalezar-arabic-400-normal.woff2")


def medallion():
    for part, name in (("all", "medallion.svg"), ("ring", "medallion-ring.svg"), ("core", "medallion-core.svg")):
        write(name, medallion_svg(part=part, **MEDALLION))


def rosette_icon():
    """Coloured 12-petal rosette, used on generated book covers."""
    write("rosette12.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-32 -32 64 64">
  <circle r="31" fill="{P["green"]}" stroke="{P["gold"]}" stroke-width="1.5"/>
  {rosette12(27, P["ivory"], P["turq"], line=P["gold_deep"])}
</svg>''')


# --------------------------------------------------------------------------
# 2. Glazed hexagonal tile wall (seamless pattern)
# --------------------------------------------------------------------------
def hex_wall(name="hex-wall.svg", r=22, cols=6, rows=6, seed=7, tones=None, grout=None, glaze=.38, tile=.965):
    """tile = size of each hexagon relative to its cell (1 = no grout)."""
    rnd = random.Random(seed)
    W = math.sqrt(3) * r
    TW, TH = cols * W, rows * 1.5 * r
    tones = tones or ["#2fb3b8", "#33b9ad", "#2aa9a6", "#3cc0b4", "#26a19f", "#45c4b8", "#2db0b0", "#38b7a4"]
    grout = grout or P["grout"]
    colour = {(i, j): rnd.choice(tones) for i in range(cols) for j in range(rows)}
    sheen = {(i, j): rnd.uniform(.55, 1) for i in range(cols) for j in range(rows)}
    shapes = []
    for j in range(-1, rows + 1):
        for i in range(-1, cols + 1):
            cx = W / 2 + i * W + (j % 2) * W / 2
            cy = r + j * 1.5 * r
            k = (i % cols, j % rows)
            pts = " ".join(xy((cx + px * tile, cy + py * tile))
                           for px, py in (pt(r, a) for a in range(0, 360, 60)))
            shapes.append(f'<polygon points="{pts}" fill="{colour[k]}"/>')
            shapes.append(f'<polygon points="{pts}" fill="url(#g)" opacity="{n(sheen[k])}"/>')
    write(name, f'''
<svg xmlns="http://www.w3.org/2000/svg" width="{n(TW)}" height="{n(TH)}" viewBox="0 0 {n(TW)} {n(TH)}">
  <defs>
    <radialGradient id="g" cx=".32" cy=".28" r=".8">
      <stop offset="0" stop-color="#fff" stop-opacity="{glaze}"/>
      <stop offset=".55" stop-color="#fff" stop-opacity="0"/>
      <stop offset="1" stop-color="#05362e" stop-opacity=".22"/>
    </radialGradient>
  </defs>
  <rect width="100%" height="100%" fill="{grout}"/>
  {"".join(shapes)}
</svg>''')


def hex_lines(r=22):
    W = math.sqrt(3) * r
    d = (f"M0,{n(.5 * r)} L{n(W / 2)},0 L{n(W)},{n(.5 * r)} M0,{n(.5 * r)} V{n(1.5 * r)} "
         f"L{n(W / 2)},{n(2 * r)} L{n(W)},{n(1.5 * r)} V{n(.5 * r)} M{n(W / 2)},{n(2 * r)} V{n(3 * r)}")
    write("hex-lines.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" width="{n(W)}" height="{n(3 * r)}" viewBox="0 0 {n(W)} {n(3 * r)}">
  <path d="{d}" fill="none" stroke="#000" stroke-width="1.2"/>
</svg>''')


# --------------------------------------------------------------------------
# 3. Friezes: lotus-and-bud (horizontal) and rosette band (vertical)
# --------------------------------------------------------------------------
def lotus_frieze():
    W, H, base = 80, 40, 31
    garl = " ".join(f"M{x1},{base} Q{(x1 + x2) / 2},{base + 6} {x2},{base}" for x1, x2 in ((-20, 20), (20, 60), (60, 100)))
    write("lotus-frieze.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{P["green"]}"/>
  <rect y="0" width="{W}" height="2" fill="{P["gold"]}"/>
  <rect y="{H - 2}" width="{W}" height="2" fill="{P["gold"]}"/>
  <path d="M0,3.6 H{W} M0,{H - 3.6} H{W}" stroke="{P["gold_light"]}" stroke-width=".5" opacity=".7"/>
  <path d="{garl}" fill="none" stroke="{P["gold_light"]}" stroke-width="1.1"/>
  <g transform="translate(20 {base}) scale(.58)">{lotus(fill2=P["turq_light"], sepal=P["jade"])}</g>
  <g transform="translate(60 {base}) scale(.58)">{bud(fill=P["turq_light"], sepal=P["jade"])}</g>
</svg>''')


def lotus_line():
    """Fine line-art lotus-and-bud frieze, used as a CSS mask (colour from CSS).

    Drawn for a tile shown ~22px tall, so strokes stay close to one screen pixel.
    """
    W, H, base, s = 64, 24, 19.5, .4
    sw = n(.85 / s)                       # ~.85 units after scaling
    attrs = f'fill="none" stroke="#000" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    flower = (f'<path d="M-2,-6 C-10,-9 -16,-18 -19,-30"/><path d="M2,-6 C10,-9 16,-18 19,-30"/>'
              f'<path transform="translate(0,-7) rotate(-20)" d="{petal(0, 33, 4.6)}"/>'
              f'<path transform="translate(0,-7) rotate(20)" d="{petal(0, 33, 4.6)}"/>'
              f'<path transform="translate(0,-7)" d="{petal(0, 40, 5.4)}"/>'
              f'<path d="M-7,0 C-7,-5 -3.5,-7.5 0,-7.5 C3.5,-7.5 7,-5 7,0"/>')
    budd = (f'<path transform="translate(0,-6)" d="{petal(0, 26, 5.6)}"/>'
            f'<path d="M-1,-5 C-8,-9 -9,-19 -3.5,-27"/><path d="M1,-5 C8,-9 9,-19 3.5,-27"/>'
            f'<path d="M-6,0 C-6,-4.5 -3,-6.5 0,-6.5 C3,-6.5 6,-4.5 6,0"/>')
    garl = " ".join(f"M{x1 + 2.8},{base} Q{(x1 + x2) / 2},{base + 3.2} {x2 - 2.8},{base}"
                    for x1, x2 in ((-16, 16), (16, 48), (48, 80)))
    write("lotus-line.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <path d="{garl}" fill="none" stroke="#000" stroke-width=".7" stroke-linecap="round"/>
  <g transform="translate(16 {base}) scale({s})" {attrs}>{flower}</g>
  <g transform="translate(48 {base}) scale({s})" {attrs}>{budd}</g>
  <circle cx="32" cy="{base + 1.6}" r=".9"/><circle cx="0" cy="{base + 1.6}" r=".9"/><circle cx="64" cy="{base + 1.6}" r=".9"/>
</svg>''')


def rosette_band():
    S = 32
    write("rosette-band.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">
  <rect width="{S}" height="{S}" fill="{P["green"]}"/>
  <rect x="2" y="1" width="{S - 4}" height="{S - 2}" fill="none" stroke="{P["gold"]}" stroke-width=".7"/>
  <rect x="0" width="1.4" height="{S}" fill="{P["gold"]}"/><rect x="{S - 1.4}" width="1.4" height="{S}" fill="{P["gold"]}"/>
  <g transform="translate({S / 2} {S / 2})">{rosette12(12, P["ivory"], P["turq"], line=P["gold_deep"], sepals=False)}</g>
</svg>''')


# --------------------------------------------------------------------------
# 4. Shapes used as CSS masks / icons (colour comes from CSS)
# --------------------------------------------------------------------------
def masks():
    write("star8.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24"><path d="{point_star(8, 12, 7)}"/></svg>''')
    write("rosette-mask.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24">{ring_of(12, f'<path d="{petal(2.5, 12, 2.4)}"/>')}<circle r="3"/></svg>''')
    write("bud-mask.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -36 20 38">{bud(fill="#000", sepal="#000", line="#000", calyx="#000")}</svg>''')
    # Book cover silhouette: rectangle crowned with Persepolis stepped merlons
    d = ["M0,150 V9"]
    for i in range(5):
        x = i * 20
        d.append(f"L{n(x + .8)},9 V6 H{n(x + 4)} V3 H{n(x + 7.5)} V0 H{n(x + 12.5)} V3 H{n(x + 16)} V6 H{n(x + 19.2)} V9")
    d.append("L100,9 V150Z")
    write("cover-shape.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 150" preserveAspectRatio="none">
  <path d="{" ".join(d)}"/>
</svg>''')
    write("cover-line.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 150" preserveAspectRatio="none">
  <rect x="1" y="1" width="98" height="148" fill="none" stroke="{P["gold"]}" stroke-width="1.2" vector-effect="non-scaling-stroke"/>
  <rect x="4" y="3" width="92" height="144" fill="none" stroke="{P["gold"]}" stroke-width=".6" vector-effect="non-scaling-stroke" opacity=".8"/>
</svg>''')
    write("scallop.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200"><path d="{scallop(12, 86, 25)}"/></svg>''')


def favicon():
    write("favicon.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24">
  <path d="{point_star(8, 12, 8.4)}" fill="{P["green"]}"/>
  <path d="{point_star(8, 8.6, 5.2, 22.5)}" fill="{P["turq"]}"/>
  <path d="{point_star(8, 4.4, 2.6)}" fill="{P["ivory"]}"/>
  <circle r="1.2" fill="{P["gold"]}"/>
</svg>''')


if __name__ == "__main__":
    medallion()
    rosette_icon()
    hex_wall()
    hex_wall("hex-wall-night.svg", seed=11, grout="#0c302b", tile=.97,
             tones=["#0f3d38", "#124640", "#0d3631", "#16504a", "#0f3a35", "#1a5a52"], glaze=.2)
    hex_lines()
    lotus_frieze()
    lotus_line()
    rosette_band()
    masks()
    favicon()
