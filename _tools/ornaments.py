#!/usr/bin/env python3
"""
Generates the decorative SVG artwork of the site (hex tile wall, rosette
medallion, star-and-cross border, arch mask, small icons) from one palette.

Usage:  python3 _tools/ornaments.py        (writes into assets/img/)

Edit PALETTE below and re-run to re-colour every ornament at once.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "img"

PALETTE = {
    "turq":       "#2fb3c2",   # glazed tile turquoise
    "turq_light": "#7ed6dc",
    "turq_deep":  "#16879a",
    "grout":      "#a9e2e4",
    "lapis":      "#17265e",   # medallion ground
    "lapis_deep": "#0d1840",
    "ivory":      "#fbf8f1",
    "gold":       "#c9a14a",
    "gold_deep":  "#8f6c27",
    "brick":      "#9b6b4b",
}
P = PALETTE


def n(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pt(r, deg):
    a = math.radians(deg - 90)
    return (r * math.cos(a), r * math.sin(a))


def xy(p):
    return f"{n(p[0])},{n(p[1])}"


def star_polygon(count, step, r, rot=0.0):
    """Path for the star polygon {count/step} (may be a compound of polygons)."""
    g = math.gcd(count, step)
    out = []
    for s in range(g):
        pts, i = [], s
        for _ in range(count // g):
            pts.append(pt(r, rot + i * 360 / count))
            i = (i + step) % count
        out.append("M" + " L".join(xy(p) for p in pts) + "Z")
    return "".join(out)


def point_star(points, r_out, r_in, rot=0.0):
    pts = []
    for i in range(points * 2):
        pts.append(pt(r_out if i % 2 == 0 else r_in, rot + i * 180 / points))
    return "M" + " L".join(xy(p) for p in pts) + "Z"


def scallop(lobes, r_valley, r_arc, rot=0.0):
    d = ["M" + xy(pt(r_valley, rot))]
    for i in range(1, lobes + 1):
        d.append(f"A{n(r_arc)},{n(r_arc)} 0 0 1 {xy(pt(r_valley, rot + i * 360 / lobes))}")
    return "".join(d) + "Z"


def write(name, body):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(body.strip() + "\n", encoding="utf-8")
    print("wrote", OUT / name)


# --------------------------------------------------------------------------
# 1. Rosette medallion (the hero piece) -- 16-fold, scalloped, interlaced
# --------------------------------------------------------------------------
def rosette():
    L = 16
    leaf = "M0,-9 C5,-4 5,2 0,6 C-5,2 -5,-4 0,-9Z"
    tiny = "M0,-4.5 C2.4,-2 2.4,1 0,3 C-2.4,1 -2.4,-2 0,-4.5Z"

    def ribbon(d, w=4.6, inner=2.6, core=P["turq"]):
        return (f'<path d="{d}" fill="none" stroke="{P["lapis_deep"]}" stroke-width="{w + 1.6}" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="{P["ivory"]}" stroke-width="{w}" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="{core}" stroke-width="{inner}" stroke-linejoin="round"/>')

    lobe_leaves = "".join(
        f'<use href="#leaf" transform="rotate({n((i + .5) * 360 / L)}) translate(0,-85)"/>'
        for i in range(L))
    cusp_dots = "".join(
        f'<circle cx="{n(pt(83.5, i * 360 / L)[0])}" cy="{n(pt(83.5, i * 360 / L)[1])}" r="1.6" fill="{P["gold"]}"/>'
        for i in range(L))
    ring_petals = "".join(
        f'<use href="#tiny" transform="rotate({n(i * 360 / L)}) translate(0,-63)"/>'
        for i in range(L))
    inner_petals = "".join(
        f'<use href="#tiny" transform="rotate({n((i + .5) * 360 / 8)}) translate(0,-41) scale(1.25)"/>'
        for i in range(8))
    gold_ring = "".join(
        f'<circle cx="{n(pt(71, (i + .5) * 360 / L)[0])}" cy="{n(pt(71, (i + .5) * 360 / L)[1])}" r="1.9" fill="{P["gold"]}"/>'
        for i in range(L))

    body = f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-102 -102 204 204" role="img" aria-label="Decorative rosette">
  <defs>
    <path id="leaf" d="{leaf}" fill="{P["ivory"]}" stroke="{P["turq_deep"]}" stroke-width=".8"/>
    <path id="tiny" d="{tiny}" fill="{P["ivory"]}"/>
    <radialGradient id="glow" r=".75">
      <stop offset="0" stop-color="#22357a"/>
      <stop offset="1" stop-color="{P["lapis_deep"]}"/>
    </radialGradient>
  </defs>
  <path d="{scallop(L, 86, 19)}" fill="{P["gold"]}" stroke="{P["gold_deep"]}" stroke-width="1"/>
  <path d="{scallop(L, 82.5, 18)}" fill="{P["ivory"]}"/>
  <path d="{scallop(L, 80.5, 17.4)}" fill="url(#glow)"/>
  {lobe_leaves}
  {cusp_dots}
  <circle r="75" fill="none" stroke="{P["turq_light"]}" stroke-width=".6" stroke-dasharray="1.5 2.5"/>
  {gold_ring}
  {ring_petals}
  {ribbon(star_polygon(L, 5, 78, 360 / L / 2), w=3.8, inner=2.1)}
  {ribbon(star_polygon(L, 3, 56), w=2.4, inner=1.1, core=P["gold"])}
  {inner_petals}
  {ribbon(star_polygon(8, 3, 36, 22.5), w=3.6, inner=2)}
  <path d="{point_star(16, 21, 13)}" fill="{P["ivory"]}" stroke="{P["turq_deep"]}" stroke-width=".8"/>
  <path d="{point_star(8, 14, 7.5, 22.5)}" fill="{P["turq"]}" stroke="{P["lapis_deep"]}" stroke-width=".8"/>
  <path d="{point_star(8, 6.5, 3.6)}" fill="{P["lapis"]}"/>
  <circle r="2" fill="{P["gold"]}"/>
</svg>'''
    write("rosette.svg", body)


# --------------------------------------------------------------------------
# 2. Hexagonal glazed-tile wall (seamless pattern)
# --------------------------------------------------------------------------
def hex_wall(name="hex-wall.svg", r=22, cols=6, rows=6, seed=7, tones=None, grout=None, glaze=.38):
    rnd = random.Random(seed)
    W = math.sqrt(3) * r
    TW, TH = cols * W, rows * 1.5 * r
    tones = tones or ["#2fb3c2", "#36bcc9", "#29a9ba", "#3fc2cc", "#24a2b4", "#45c6cf", "#2bafbf"]
    grout = grout or P["grout"]
    colour = {(i, j): rnd.choice(tones) for i in range(cols) for j in range(rows)}
    sheen = {(i, j): rnd.uniform(.55, 1) for i in range(cols) for j in range(rows)}
    shapes = []
    for j in range(-1, rows + 1):
        for i in range(-1, cols + 1):
            cx = W / 2 + i * W + (j % 2) * W / 2
            cy = r + j * 1.5 * r
            k = (i % cols, j % rows)
            pts = " ".join(xy((cx + px * .93, cy + py * .93))
                           for px, py in (pt(r, a) for a in range(0, 360, 60)))
            shapes.append(f'<polygon points="{pts}" fill="{colour[k]}"/>')
            shapes.append(f'<polygon points="{pts}" fill="url(#g)" opacity="{n(sheen[k] * glaze / .38)}"/>')
    body = f'''
<svg xmlns="http://www.w3.org/2000/svg" width="{n(TW)}" height="{n(TH)}" viewBox="0 0 {n(TW)} {n(TH)}">
  <defs>
    <radialGradient id="g" cx=".32" cy=".28" r=".8">
      <stop offset="0" stop-color="#fff" stop-opacity="{glaze}"/>
      <stop offset=".55" stop-color="#fff" stop-opacity="0"/>
      <stop offset="1" stop-color="#05364a" stop-opacity=".22"/>
    </radialGradient>
  </defs>
  <rect width="100%" height="100%" fill="{grout}"/>
  {"".join(shapes)}
</svg>'''
    write(name, body)


def hex_lines(r=22):
    """Outline-only lattice, used as a CSS mask for subtle page textures."""
    W = math.sqrt(3) * r
    d = (f"M0,{n(.5 * r)} L{n(W / 2)},0 L{n(W)},{n(.5 * r)} M0,{n(.5 * r)} V{n(1.5 * r)} "
         f"L{n(W / 2)},{n(2 * r)} L{n(W)},{n(1.5 * r)} V{n(.5 * r)} M{n(W / 2)},{n(2 * r)} V{n(3 * r)}")
    write("hex-lines.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" width="{n(W)}" height="{n(3 * r)}" viewBox="0 0 {n(W)} {n(3 * r)}">
  <path d="{d}" fill="none" stroke="#000" stroke-width="1.2"/>
</svg>''')


# --------------------------------------------------------------------------
# 3. Star-and-cross border strip (the band at the left of the photo)
# --------------------------------------------------------------------------
CROSS = ("M-3.4,-6.2 L0,-10 L3.4,-6.2 L3.4,-3.4 L6.2,-3.4 L10,0 L6.2,3.4 L3.4,3.4 L3.4,6.2 "
         "L0,10 L-3.4,6.2 L-3.4,3.4 L-6.2,3.4 L-10,0 L-6.2,-3.4 L-3.4,-3.4Z")


def border(vertical=False):
    star = point_star(8, 10.5, 6.2)
    inner = point_star(8, 4.2, 2.4)
    g = (f'<rect width="48" height="28" fill="{P["lapis"]}"/>'
         f'<rect y="0" width="48" height="2" fill="{P["gold"]}"/><rect y="26" width="48" height="2" fill="{P["gold"]}"/>'
         f'<path transform="translate(12 14)" d="{star}" fill="{P["ivory"]}"/>'
         f'<path transform="translate(12 14)" d="{inner}" fill="{P["turq"]}"/>'
         f'<path transform="translate(36 14)" d="{CROSS}" fill="{P["turq"]}" stroke="{P["turq_light"]}" stroke-width=".7"/>'
         f'<circle cx="36" cy="14" r="1.6" fill="{P["gold"]}"/>')
    if vertical:
        write("border-v.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" width="28" height="48" viewBox="0 0 28 48">
  <g transform="rotate(90) translate(0 -28)">{g}</g>
</svg>''')
    else:
        write("border-h.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="28" viewBox="0 0 48 28">{g}</svg>''')


# --------------------------------------------------------------------------
# 4. Small shapes used as CSS masks (colour comes from CSS)
# --------------------------------------------------------------------------
def masks():
    write("star8.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24"><path d="{point_star(8, 12, 7)}"/></svg>''')
    write("cross.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 20 20"><path d="{CROSS}"/></svg>''')
    # Persian pointed arch (stretched freely by CSS mask-size: 100% 100%)
    write("arch.svg", '''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 150" preserveAspectRatio="none">
  <path d="M0,150 V46 C0,24 26,10 50,0 C74,10 100,24 100,46 V150Z"/>
</svg>''')
    write("arch-line.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 150" preserveAspectRatio="none">
  <path d="M1,149 V46 C1,24.6 26.5,11 50,1.1 C73.5,11 99,24.6 99,46 V149Z" fill="none" stroke="{P["gold"]}" stroke-width="1.4" vector-effect="non-scaling-stroke"/>
</svg>''')
    write("scallop.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200"><path d="{scallop(16, 88, 20)}"/></svg>''')


def favicon():
    write("favicon.svg", f'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24">
  <path d="{point_star(8, 12, 8.4)}" fill="{P["lapis"]}"/>
  <path d="{point_star(8, 8.6, 5.2, 22.5)}" fill="{P["turq"]}"/>
  <path d="{point_star(8, 4.4, 2.6)}" fill="{P["ivory"]}"/>
  <circle r="1.2" fill="{P["gold"]}"/>
</svg>''')


if __name__ == "__main__":
    rosette()
    hex_wall()
    hex_wall("hex-wall-night.svg", seed=11, grout="#0f2a4a",
             tones=["#123a6b", "#16427a", "#113664", "#194a84", "#0f325e", "#1a4f8a"], glaze=.22)
    hex_lines()
    border()
    border(vertical=True)
    masks()
    favicon()
