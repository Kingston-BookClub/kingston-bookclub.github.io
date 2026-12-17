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
def medallion():
    small = rosette12(14, P["ivory"], P["turq"], line=P["gold_deep"])
    rosette_band = "".join(f'<g transform="translate({xy(pt(168, i * 18))})">{small}</g>' for i in range(20))

    N = 16
    base_r, dip_r = 106, 97
    garland = []
    for i in range(2 * N):
        a1, a2 = i * 360 / (2 * N), (i + 1) * 360 / (2 * N)
        garland.append(f"M{xy(pt(base_r, a1))} Q{xy(pt(dip_r, (a1 + a2) / 2))} {xy(pt(base_r, a2))}")
    garland = " ".join(garland)
    flowers = "".join(
        f'<g transform="rotate({n(i * 360 / N)}) translate(0,-{base_r}) scale(.98)">{lotus()}</g>'
        f'<g transform="rotate({n((i + .5) * 360 / N)}) translate(0,-{base_r}) scale(.95)">{bud(fill=P["turq_light"])}</g>'
        for i in range(N))

    centre = (
        ring_of(12, f'<path d="{leaf(22, 74, 7)}" fill="{P["jade"]}" stroke="{P["gold"]}" stroke-width=".7"/>', offset=15)
        + ring_of(12, f'<path d="{petal(16, 86, 15)}" fill="url(#petal)" stroke="{P["gold_deep"]}" stroke-width=".9"/>')
        + ring_of(12, f'<path d="{petal(26, 76, 7)}" fill="{P["turq"]}" stroke="{P["green"]}" stroke-width=".5"/>')
        + ring_of(12, f'<path d="M0,-30 V-70" stroke="{P["gold_light"]}" stroke-width=".7"/>')
        + ring_of(12, f'<circle cy="-80" r="1.6" fill="{P["gold_deep"]}"/>')
    )
    boss = (f'<circle r="19" fill="{P["gold"]}" stroke="{P["gold_deep"]}" stroke-width="1"/>'
            f'<circle r="14.5" fill="{P["green"]}"/>'
            + beads(12, 11.5, 1.3, P["gold_light"]) +
            f'<circle r="7.5" fill="{P["ivory"]}" stroke="{P["gold"]}" stroke-width="1"/>'
            f'<circle r="3.2" fill="{P["gold"]}"/>')

    write("medallion.svg", f'''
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
  </defs>
  <circle r="200" fill="{P["gold"]}"/>
  <circle r="197" fill="none" stroke="{P["gold_light"]}" stroke-width="1"/>
  <circle r="194" fill="{P["green_night"]}"/>
  {beads(96, 189.5, 1.7, P["ivory"])}
  <circle r="185" fill="{P["green"]}" stroke="{P["gold"]}" stroke-width="1.2"/>
  {rosette_band}
  {beads(20, 168, 2.2, P["gold"], offset=9)}
  <circle r="151" fill="{P["ivory"]}" stroke="{P["gold"]}" stroke-width="1.2"/>
  <circle r="147" fill="url(#glaze)" stroke="{P["gold_deep"]}" stroke-width=".8"/>
  <path d="{garland}" fill="none" stroke="{P["green"]}" stroke-width="3"/>
  <path d="{garland}" fill="none" stroke="{P["gold_light"]}" stroke-width="1"/>
  {flowers}
  <circle r="95" fill="{P["ivory"]}" stroke="{P["gold"]}" stroke-width="1.2"/>
  {beads(60, 92, 1.4, P["jade"])}
  <circle r="89" fill="url(#field)" stroke="{P["gold"]}" stroke-width="1"/>
  {centre}
  {boss}
</svg>''')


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
