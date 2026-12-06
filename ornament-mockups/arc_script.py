"""Handwritten one-line style (Sacramento) bent into arcs, for every couple.

Usage: python3 arc_script.py <fonts_dir> <out_dir>
"""
import math
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import symbols as S  # noqa: E402
import styles as T  # noqa: E402
import knight as K  # noqa: E402
from round2 import COUPLES  # noqa: E402

B = S.B
FAM = "Sacramento"
XLINK = 'xmlns:xlink="http://www.w3.org/1999/xlink"'
_n = [0]


def on_arc(text, r, y_ref, smile=False, max_deg=120, max_h=110, size=200, fam=FAM):
    """Text on a circular arc centred on x=200.
    Arch: baseline apex at y=y_ref, letters stand outward.  Smile: baseline bottom at y=y_ref."""
    f = None
    while size > 14:
        f = T.font(fam, size)
        L = f.getlength(text)
        x0, y0, x1, y1 = T.bbox(text, fam, size)
        if math.degrees(L / r) <= max_deg and (y1 - y0) <= max_h:
            break
        size -= 2
    L = T.font(fam, size).getlength(text)
    half = math.radians(min(170, max_deg + 30) / 2)
    if smile:
        cx, cy = 200, y_ref - r
        a0, a1, sweep = math.pi / 2 + half, math.pi / 2 - half, 0
    else:
        cx, cy = 200, y_ref + r
        a0, a1, sweep = -math.pi / 2 - half, -math.pi / 2 + half, 1
    p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0))
    p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
    _n[0] += 1
    pid = f"p{_n[0]}"
    start = (r * 2 * half - L) / 2
    return (f'<defs><path id="{pid}" d="M{p0[0]:.1f} {p0[1]:.1f} A{r} {r} 0 0 {sweep} {p1[0]:.1f} {p1[1]:.1f}"/></defs>'
            f'<text font-family="{fam}" font-size="{size}" fill="{B}">'
            f'<textPath xlink:href="#{pid}" startOffset="{start:.1f}">{text.replace("&", "&amp;")}</textPath></text>')


def wrap(body):
    return S.svg_wrap(body).replace('<svg xmlns="http://www.w3.org/2000/svg"',
                                    f'<svg xmlns="http://www.w3.org/2000/svg" {XLINK}')


def arch(a, b, sym):            # full line over a round arch, symbol underneath
    return wrap(on_arc(f"{a} & {b}", 165, 185, max_deg=118) + S.place(sym, cy=262, max_w=150, max_h=60))


def gentle(a, b, sym):          # flatter arch, closest to the original
    return wrap(on_arc(f"{a} & {b}", 300, 180, max_deg=66) + S.place(sym, cy=258, max_w=150, max_h=60))


def smile(a, b, sym):           # symbol on top, names curving underneath
    return wrap(S.place(sym, cy=158, max_w=150, max_h=60) + on_arc(f"{a} & {b}", 230, 300, smile=True, max_deg=96))


def ring(a, b, sym):            # first name arched over, second name smiling under, symbol centred
    return wrap(on_arc(f"{a} &", 135, 150, max_deg=105, max_h=84)
                + S.place(sym, cy=190, max_w=120, max_h=40)
                + on_arc(b, 150, 342, smile=True, max_deg=80, max_h=84))


SETS = [
    (arch, "arc_script_arch", "Handwritten in an arch", "24_set_handwritten_arch.jpg", 500),
    (gentle, "arc_script_gentle", "Handwritten — gentle arch", "25_set_handwritten_gentle_arch.jpg", 520),
    (smile, "arc_script_smile", "Handwritten — curve underneath", "26_set_handwritten_smile.jpg", 540),
    (ring, "arc_script_ring", "Handwritten — names around the symbol", "27_set_handwritten_ring.jpg", 560),
]

if __name__ == "__main__":
    for fn, key, title, fname, seed in SETS:
        tiles, labels = [], []
        for i, (a, b, sym) in enumerate(COUPLES):
            sv = fn(a, b, sym)
            (S.LASER / f"{key}_{a}_{b}.svg").write_text(sv)
            tiles.append(S.ornament(sv, seed=seed + i))
            labels.append(f"{a} & {b}")
        K.sheet(tiles, labels, fname, title)
    print("done")
