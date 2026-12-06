"""Hofstee split monogram: 12 versions modelled on the 'Thomas' cutting-board reference,
plus arc versions where the band and cursive name curve.

Usage: python3 mono12.py <fonts_dir> <out_dir>
"""
import math
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import symbols as S  # noqa: E402
import styles as T  # noqa: E402
import knight as K  # noqa: E402

B, W = S.B, S.W
NAME, LETTER = "Hofstee", "H"


def big_letter(serif, size=320, weight=None, cy=200):
    x0, y0, x1, y1 = T.bbox(LETTER, serif, size)
    base = cy - (y0 + y1) / 2
    wt = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="200" y="{base:.1f}" text-anchor="middle" font-family="{serif}"{wt} '
            f'font-size="{size}" fill="{B}">{LETTER}</text>'), (y1 - y0)


def knockout(el, k=7):
    """White outline copy of a text element, drawn underneath, so crossings stay clean."""
    return el.replace(f'fill="{B}"', f'fill="{W}" stroke="{W}" stroke-width="{k}" stroke-linejoin="round"') + el


def split_monogram(serif="Playfair Display", script="Great Vibes", tilt=-8, band=74, weight=None,
                   lines=True, stagger=16, line_w=2.6, name_w=300, name_h_mul=1.25, ext=0, size=320):
    letter, cap = big_letter(serif, size, weight)
    top, bot = 200 - band / 2, 200 + band / 2
    name = T.txt(NAME, script, 200, 200, name_w, band * name_h_mul, size=200)
    ln = ""
    if lines:
        ln = (f'<line x1="{58 - ext}" y1="{top + 4}" x2="{330 + ext}" y2="{top + 4}" stroke="{B}" stroke-width="{line_w}"/>'
              f'<line x1="{58 + stagger - ext}" y1="{bot - 4}" x2="{330 + stagger + ext}" y2="{bot - 4}" stroke="{B}" stroke-width="{line_w}"/>')
    return S.svg_wrap(
        letter + f'<g transform="rotate({tilt} 200 200)">'
        f'<rect x="-80" y="{top}" width="560" height="{band}" fill="{W}"/>{ln}{knockout(name)}</g>')


def arc_monogram(serif="Playfair Display", script="Great Vibes", smile=False, band=74, weight=None,
                 R=240, size=320, name_h_mul=1.25):
    """Band and name follow an arc (arch over the top, or a smile)."""
    letter, cap = big_letter(serif, size, weight)
    if smile:
        cx, cy = 200, 200 - R
        sweep = 0
    else:
        cx, cy = 200, 200 + R
        sweep = 1
    half = math.radians(40)

    def arc(r, ex=0.0):
        a0 = (-math.pi / 2 - half - ex) if not smile else (math.pi / 2 + half + ex)
        a1 = (-math.pi / 2 + half + ex) if not smile else (math.pi / 2 - half - ex)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 0 {sweep} {x1:.1f} {y1:.1f}"

    # fit the script, then sit its ink centre on the middle of the band
    sz = T.fit(NAME, script, 290, band * name_h_mul, 200)
    x0, y0, x1, y1 = T.bbox(NAME, script, sz)
    c = -(y0 + y1) / 2                       # ink centre above baseline
    rb = R - c if not smile else R + c       # baseline radius
    plen = rb * 2 * (half + 0.25)
    start = (plen - (x1 - x0)) / 2 - x0
    text = (f'<defs><path id="np" d="{arc(rb, 0.25)}"/></defs>'
            f'<text font-family="{script}" font-size="{sz}" fill="{B}">'
            f'<textPath xlink:href="#np" startOffset="{start:.1f}">{NAME}</textPath></text>')
    body = (letter
            + f'<path d="{arc(R, 0.15)}" fill="none" stroke="{W}" stroke-width="{band}"/>'
            + f'<path d="{arc(R + band / 2 - 4, 0.10)}" fill="none" stroke="{B}" stroke-width="2.6"/>'
            + f'<path d="{arc(R - band / 2 + 4, 0.10)}" fill="none" stroke="{B}" stroke-width="2.6"/>'
            + knockout(text))
    return S.svg_wrap(body).replace('<svg xmlns="http://www.w3.org/2000/svg"',
                                    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"')


VERSIONS = [
    ("Closest to reference · Great Vibes", dict()),
    ("Parisienne script", dict(script="Parisienne")),
    ("Alex Brush script", dict(script="Alex Brush")),
    ("Pinyon Script (formal)", dict(script="Pinyon Script")),
    ("Allura script", dict(script="Allura")),
    ("Straight band", dict(tilt=0)),
    ("Bold Didone H", dict(serif="Abril Fatface", size=300)),
    ("Bold H · Parisienne · straight", dict(serif="Abril Fatface", script="Parisienne", tilt=0, size=300)),
    ("Roman H · Alex Brush", dict(serif="Cinzel", weight="700", script="Alex Brush", tilt=-6, size=300)),
    ("No lines · clean gap", dict(lines=False, band=66)),
    ("Steeper tilt · long lines", dict(tilt=-12, ext=30, stagger=22)),
    ("Casual script · Dancing", dict(script="Dancing Script", name_h_mul=1.0)),
]

ARCS = [
    ("Arch · Great Vibes", dict()),
    ("Arch · Parisienne", dict(script="Parisienne")),
    ("Smile · Great Vibes", dict(smile=True)),
    ("Arch · bold H · Alex Brush", dict(serif="Abril Fatface", script="Alex Brush", size=300)),
]

if __name__ == "__main__":
    tiles, labels = [], []
    for i, (name, kw) in enumerate(VERSIONS):
        sv = split_monogram(**kw)
        (S.LASER / f"hofstee12_{i + 1:02d}_{S.slug(name)}.svg").write_text(sv)
        tiles.append(S.ornament(sv, seed=400 + i))
        labels.append(f"{i + 1} · {name}")
    K.sheet(tiles[:6], labels[:6], "21_hofstee_versions_1-6.jpg", "Hofstee split monogram — versions 1–6")
    K.sheet(tiles[6:], labels[6:], "22_hofstee_versions_7-12.jpg", "Hofstee split monogram — versions 7–12")
    t2, l2 = [], []
    for i, (name, kw) in enumerate(ARCS):
        sv = arc_monogram(**kw)
        (S.LASER / f"hofstee_arc_{i + 1:02d}_{S.slug(name)}.svg").write_text(sv)
        t2.append(S.ornament(sv, seed=430 + i))
        l2.append(f"A{i + 1} · {name}")
    K.sheet(t2, l2, "23_hofstee_arc_versions.jpg", "Hofstee — curved band with cursive")
    print("done")
