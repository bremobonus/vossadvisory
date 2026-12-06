"""Hofstee split monogram, round 2: refined lines, matching script from the couples' set, arched option.

Usage: python3 hofstee2.py <fonts_dir> <out_dir>
"""
import math
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import symbols as S  # noqa: E402
import styles as T  # noqa: E402
import knight as K  # noqa: E402
import mono12 as M  # noqa: E402

B, W = S.B, S.W


def bold(el, w=2.4):
    return el.replace(f'fill="{B}"', f'fill="{B}" stroke="{B}" stroke-width="{w}" stroke-linejoin="round"')


def knock(el, k=9):
    return el.replace(f'fill="{B}"', f'fill="{W}"').replace(f'stroke="{B}"', f'stroke="{W}"') \
        .replace('stroke-width="2.4"', f'stroke-width="{k}"') if 'stroke=' in el else M.knockout(el, k)


def split(script="Sacramento", serif="Playfair Display", tilt=-8, band=96, size=330, lines=True,
          weight=None, thick=True, name_w=280, name_h=104):
    letter, _ = M.big_letter(serif, size, weight)
    x0, _, x1, _ = T.bbox("H", serif, size)
    hw = x1 - x0
    lx0, lx1 = 200 - hw / 2 - 14, 200 + hw / 2 + 14          # lines just past the H
    top, bot = 200 - band / 2, 200 + band / 2
    name = T.txt("Hofstee", script, 200, 200, name_w, name_h, size=200)
    if thick:
        name = bold(name)
        under = name.replace(f'fill="{B}" stroke="{B}" stroke-width="2.4"', f'fill="{W}" stroke="{W}" stroke-width="10"')
        name = under + name
    else:
        name = M.knockout(name, 8)
    ln = ""
    if lines:
        ln = (f'<line x1="{lx0 - 10:.0f}" y1="{top + 4}" x2="{lx1 - 10:.0f}" y2="{top + 4}" stroke="{B}" stroke-width="3"/>'
              f'<line x1="{lx0 + 10:.0f}" y1="{bot - 4}" x2="{lx1 + 10:.0f}" y2="{bot - 4}" stroke="{B}" stroke-width="3"/>')
    return S.svg_wrap(letter + f'<g transform="rotate({tilt} 200 200)">'
                      f'<rect x="-80" y="{top}" width="560" height="{band}" fill="{W}"/>{ln}{name}</g>')


def arched(serif="Playfair Display", size=330, R=230, band=96):
    """Band curves over the H; name follows it, letter by letter (same script as the couples)."""
    import ref_set as RS
    letter, _ = M.big_letter(serif, size)
    cx, cy = 200, 200 + R
    half = math.radians(36)

    def arc(r):
        a0, a1 = -math.pi / 2 - half, -math.pi / 2 + half
        return (f"M{cx + r * math.cos(a0):.1f} {cy + r * math.sin(a0):.1f} "
                f"A{r} {r} 0 0 1 {cx + r * math.cos(a1):.1f} {cy + r * math.sin(a1):.1f}")
    sz = 82
    f = T.font("Sacramento", sz)
    x0, y0, x1, y1 = T.bbox("Hofstee", "Sacramento", sz)
    rb = R - (-(y0 + y1) / 2)                                      # baseline radius so ink is centred on band
    name = RS.script_arc("Hofstee", rb, 200 + R - rb, size=sz)
    under = name.replace(f'fill="{B}" stroke="{B}" stroke-width="2.4"', f'fill="{W}" stroke="{W}" stroke-width="10"')
    return S.svg_wrap(letter
                      + f'<path d="{arc(R)}" fill="none" stroke="{W}" stroke-width="{band}"/>'
                      + f'<path d="{arc(R + band / 2 - 4)}" fill="none" stroke="{B}" stroke-width="3"/>'
                      + f'<path d="{arc(R - band / 2 + 4)}" fill="none" stroke="{B}" stroke-width="3"/>'
                      + under + name)


VERSIONS = [
    ("Matching script · tilted", split()),
    ("Matching script · straight", split(tilt=0)),
    ("Matching script · arched band", arched()),
    ("Matching script · bold H", split(serif="Abril Fatface", size=300)),
    ("Matching script · no lines", split(lines=False, band=88)),
    ("Formal script · tidy lines", split(script="Great Vibes", thick=False, band=80, name_h=100, size=320)),
]

if __name__ == "__main__":
    tiles, labels = [], []
    for i, (name, sv) in enumerate(VERSIONS):
        p = S.LASER / f"hofstee_r2_{i + 1:02d}_{S.slug(name)}.svg"
        p.write_text(sv)
        tiles.append(S.ornament(sv, seed=700 + i))
        labels.append(f"{i + 1} · {name}")
    K.sheet(tiles, labels, "30_hofstee_round2.jpg", "Hofstee split monogram — round 2")
    print("done")
