import re, sys
sys.path.insert(0, "/home/amir/Documents/kingston-bookclub/_tools")
import ornaments as o

variants = [
    ("current", "Current", dict()),
    ("v1", "1 · Open book at the centre", dict(centre="book")),
    ("v2a", "2a · Ferdowsi verse inscription", dict(band="verse")),
    ("v2b", "2b · Old Persian cuneiform ring", dict(band="cuneiform")),
    ("v3", "3 · Books alternate with lotus flowers", dict(lotus_alt="book")),
    ("v4", "4 · Clay tablets in the rosette band", dict(band="tablets")),
    ("v12", "1 + 2a · Book centre + verse ring", dict(centre="book", band="verse")),
]
def scoped(svg, key):
    svg = re.sub(r'id="([^"]+)"', lambda m: f'id="{key}-{m.group(1)}"', svg)
    svg = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{key}-{m.group(1)})', svg)
    return re.sub(r'href="#([^"]+)"', lambda m: f'href="#{key}-{m.group(1)}"', svg)

def page(items, cols, size):
    cells = "".join(f'<figure>{scoped(o.medallion_svg(**kw), key)}<figcaption>{label}</figcaption></figure>' for key, label, kw in items)
    return f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:"Amiri";src:url(f/amiri-arabic-700-normal.woff2);font-weight:700}}
@font-face{{font-family:"Noto Sans Old Persian";src:url(f/noto-sans-old-persian-old-persian-400-normal.woff2)}}
@font-face{{font-family:"Cormorant";src:url(f/cormorant-garamond-latin-600-normal.woff2);font-weight:600}}
body{{margin:0;padding:18px;background:#faf7ef;display:grid;grid-template-columns:repeat({cols},{size}px);gap:22px 26px;justify-content:center}}
figure{{margin:0;text-align:center}} svg{{width:{size}px;height:{size}px;display:block}}
figcaption{{font:600 22px Cormorant,serif;color:#0f4a40;margin-top:6px}}</style>{cells}'''

open("/tmp/bc-preview/variants/all.html","w").write(page(variants, 4, 340))
for key, label, kw in variants[1:]:
    open(f"/tmp/bc-preview/variants/{key}.html","w").write(page([(key,label,kw)], 1, 760))
