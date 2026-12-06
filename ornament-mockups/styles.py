"""12 lettering styles for one couple (Grace & Mark) + fixed Hofstee split monogram.

Usage: python3 styles.py <fonts_dir> <out_dir>
"""
import math
import sys
from pathlib import Path

from PIL import ImageFont

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import symbols as S  # noqa: E402
import knight as K  # noqa: E402

B, W = S.B, S.W
FILES = {
    "Great Vibes": "GreatVibes-Regular.ttf", "Pinyon Script": "PinyonScript-Regular.ttf",
    "Dancing Script": "DancingScript.ttf", "Pacifico": "Pacifico-Regular.ttf",
    "Sacramento": "Sacramento-Regular.ttf", "Amatic SC": "AmaticSC-Bold.ttf",
    "Abril Fatface": "AbrilFatface-Regular.ttf", "Bebas Neue": "BebasNeue-Regular.ttf",
    "Cormorant Garamond": "CormorantGaramond-Italic.ttf", "Rye": "Rye-Regular.ttf",
    "Josefin Sans": "JosefinSans.ttf", "Kaushan Script": "KaushanScript-Regular.ttf",
    "Parisienne": "Parisienne-Regular.ttf", "Alex Brush": "AlexBrush-Regular.ttf",
    "Lobster": "Lobster-Regular.ttf", "Cinzel": "Cinzel.ttf", "Allura": "Allura.ttf",
    "Playfair Display": "PlayfairDisplay.ttf", "Satisfy": "Satisfy-Regular.ttf", "Arizonia": "Arizonia-Regular.ttf",
    "Playfair Display Italic": "PlayfairDisplay-Italic.ttf", "Cormorant Upright": "CormorantGaramond-Regular.ttf",
    "Cinzel Decorative": "CinzelDecorative-Regular.ttf", "Marcellus": "Marcellus-Regular.ttf",
}
_cache = {}


def font(fam, size):
    return _cache.setdefault((fam, size), ImageFont.truetype(str(FONTS / FILES[fam]), size))


def bbox(text, fam, size, spacing=0):
    b = font(fam, size).getbbox(text, anchor="ls")
    return b[0], b[1], b[2] + spacing * (len(text) - 1), b[3]


def fit(text, fam, max_w, max_h, size=160, spacing=0):
    while size > 12:
        x0, y0, x1, y1 = bbox(text, fam, size, spacing)
        if x1 - x0 <= max_w and y1 - y0 <= max_h:
            return size
        size -= 2
    return size


def txt(text, fam, cx, cy, max_w, max_h, italic=False, spacing=0, weight=None, size=160):
    """Text centred on (cx, cy) by its real ink box, auto-fitted into max_w x max_h."""
    sz = fit(text, fam, max_w, max_h, size, spacing)
    x0, y0, x1, y1 = bbox(text, fam, sz, spacing)
    base = cy - (y0 + y1) / 2
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    wt = f' font-weight="{weight}"' if weight else ""
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{cx}" y="{base:.1f}" text-anchor="middle" font-family="{fam}" font-size="{sz}"'
            f'{extra}{wt}{st} fill="{B}">{text.replace("&", "&amp;")}</text>')


def sym(cy=200, w=110, h=44):
    return S.place(S.truck_trailer(), cy=cy, max_w=w, max_h=h)


A, Bn = "Grace", "Mark"


def stacked(fam, **kw):
    """Name / symbol / name, both names fitted to the same box."""
    return S.svg_wrap(txt(A, fam, 200, 128, 290, 92, **kw) + sym(203)
                      + txt(Bn, fam, 200, 280, 290, 92, **kw))


def style_list():
    out = []
    out.append(("Great Vibes · flowing script", stacked("Great Vibes")))
    out.append(("Pinyon Script · formal copperplate", stacked("Pinyon Script")))
    out.append(("Dancing Script · casual", stacked("Dancing Script")))
    out.append(("Pacifico · retro bold", stacked("Pacifico")))
    # 5 one line with ampersand, monoline script
    out.append(("Sacramento · one line",
                S.svg_wrap(txt(f"{A} & {Bn}", "Sacramento", 200, 168, 320, 90)
                           + sym(250, 140, 56))))
    out.append(("Amatic SC · hand-lettered caps",
                S.svg_wrap(txt(A.upper(), "Amatic SC", 200, 130, 280, 100, spacing=6) + sym(203)
                           + txt(Bn.upper(), "Amatic SC", 200, 278, 280, 100, spacing=6))))
    # 7 bold serif caps + script ampersand
    out.append(("Abril Fatface + script &",
                S.svg_wrap(txt(A.upper(), "Abril Fatface", 200, 122, 270, 72, spacing=4)
                           + txt("&", "Great Vibes", 200, 196, 80, 64)
                           + txt(Bn.upper(), "Abril Fatface", 200, 268, 270, 72, spacing=4)
                           + sym(330, 90, 34))))
    # 8 modern block caps between rules
    rules = "".join(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{B}" stroke-width="3"/>'
                    for x0, x1, y in ((90, 310, 82), (60, 340, 172), (60, 340, 236), (90, 310, 322)))
    out.append(("Bebas Neue · modern with rules",
                S.svg_wrap(rules + txt(A.upper(), "Bebas Neue", 200, 128, 240, 72, spacing=10)
                           + sym(204, 110, 40)
                           + txt(Bn.upper(), "Bebas Neue", 200, 280, 240, 72, spacing=10))))
    out.append(("Cormorant · classic italic", stacked("Cormorant Garamond", italic=True)))
    # 10 western/rustic
    out.append(("Rye · rustic western",
                S.svg_wrap(txt(A.upper(), "Rye", 200, 128, 270, 70, spacing=2) + sym(203, 130, 50)
                           + txt(Bn.upper(), "Rye", 200, 278, 270, 70, spacing=2))))
    # 11 names arched around the edge, symbol large in the middle
    arc = (S.letters_on_arc(A.upper(), 200, 200, 138, -145, -35, 38, family="Josefin Sans")
           + S.letters_on_arc(Bn.upper(), 200, 200, 138, 130, 50, 38, family="Josefin Sans", flip=True))
    out.append(("Arched caps · big symbol",
                S.svg_wrap(arc + S.place(S.truck_trailer(), cy=205, max_w=210, max_h=90)
                           + S.R_star(70, 205, 6) + S.R_star(330, 205, 6))))
    out.append(("Kaushan · brush script", stacked("Kaushan Script")))
    return out


# ------------------------------------------------------------------ Hofstee split monogram (fixed)
def monogram(script="Allura", serif="Playfair Display", weight=None, tilt=0, band=118):
    """Name sits fully inside a clear band; the letter is cut cleanly above and below."""
    size = 300
    x0, y0, x1, y1 = bbox("H", serif, size)
    base = 200 - (y0 + y1) / 2
    wt = f' font-weight="{weight}"' if weight else ""
    inner_h = band - 30
    name = txt("Hofstee", script, 200, 200, 270, inner_h)
    top, bot = 200 - band / 2, 200 + band / 2
    return S.svg_wrap(
        f'<text x="200" y="{base:.1f}" text-anchor="middle" font-family="{serif}"{wt} font-size="{size}" fill="{B}">H</text>'
        f'<g transform="rotate({tilt} 200 200)">'
        f'<rect x="-60" y="{top}" width="520" height="{band}" fill="{W}"/>'
        f'<line x1="62" y1="{top + 7}" x2="338" y2="{top + 7}" stroke="{B}" stroke-width="3"/>'
        f'<line x1="62" y1="{bot - 7}" x2="338" y2="{bot - 7}" stroke="{B}" stroke-width="3"/>'
        f'{name}</g>')


if __name__ == "__main__":
    st = style_list()
    tiles, labels = [], []
    for i, (name, sv) in enumerate(st):
        (S.LASER / f"style_{i + 1:02d}_{S.slug(name)}.svg").write_text(sv)
        tiles.append(S.ornament(sv, seed=200 + i))
        labels.append(f"{i + 1} · {name}")
    K.sheet(tiles[:6], labels[:6], "13_grace_mark_styles_1-6.jpg", "Grace & Mark — styles 1–6")
    K.sheet(tiles[6:], labels[6:], "14_grace_mark_styles_7-12.jpg", "Grace & Mark — styles 7–12")

    monos = [("Allura script · straight", monogram()),
             ("Parisienne script · slight tilt", monogram("Parisienne", tilt=-6)),
             ("Bold serif H · Alex Brush", monogram("Alex Brush", serif="Abril Fatface"))]
    t2, l2 = [], []
    for i, (name, sv) in enumerate(monos):
        (S.LASER / f"monogram_hofstee_v2_{S.slug(name)}.svg").write_text(sv)
        t2.append(S.ornament(sv, seed=240 + i))
        l2.append(f"{i + 1} · {name}")
    K.sheet(t2, l2, "15_hofstee_monogram_v2.jpg", "Hofstee split monogram — fixed")
    print("done")
