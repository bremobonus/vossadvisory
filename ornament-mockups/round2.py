"""Round 2: big arched caps + big handwritten styles for every couple; serif-matched Hofstee monogram.

Usage: python3 round2.py <fonts_dir> <out_dir>
"""
import math
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import symbols as S  # noqa: E402
import styles as T  # noqa: E402
import knight as K  # noqa: E402

B, W = S.B, S.W
COUPLES = [
    ("Lauren", "Amos", S.dog_sitting()),
    ("Grace", "Mark", S.truck_trailer()),
    ("Jill", "Chris", S.two_hummingbirds()),
    ("Beth", "Alborz", S.pickleball_soccer()),
    ("Kirstin", "Phil", S.boy_and_baby()),
]
ARC_FONT = "Josefin Sans"


def arc_text(text, r, centre_deg, size, track, bottom=False, fam=ARC_FONT, max_span=150):
    """Letters spaced by their real widths along a circle, centred on centre_deg."""
    while True:
        f = T.font(fam, size)
        widths = [f.getlength(ch) for ch in text]
        total = sum(widths) + track * (len(text) - 1)
        span = math.degrees(total / r)
        if span <= max_span or size <= 20:
            break
        size -= 2
    out = []
    pos = -total / 2
    for ch, w in zip(text, widths):
        mid = pos + w / 2
        ang = centre_deg + (-1 if bottom else 1) * math.degrees(mid / r)
        a = math.radians(ang)
        x, y = 200 + r * math.cos(a), 200 + r * math.sin(a)
        rot = ang + (-90 if bottom else 90)
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-weight="600" font-size="{size}" '
                   f'text-anchor="middle" fill="{B}" transform="rotate({rot:.1f} {x:.1f} {y:.1f})">{ch}</text>')
        pos += w + track
    return "".join(out)


def arched(a, b, sym):
    # top text: baseline on r=128 (letters stand outward); bottom: cap tops toward centre
    top = arc_text(a.upper(), 110, -90, 56, 8, max_span=170)
    bot = arc_text(b.upper(), 150, 90, 62, 9, bottom=True)
    return S.svg_wrap(top + bot + S.place(sym, cy=202, max_w=170, max_h=74)
                      + S.R_star(66, 202, 6) + S.R_star(334, 202, 6))


def hand_one_line(a, b, sym):
    return S.svg_wrap(T.txt(f"{a} & {b}", "Sacramento", 200, 168, 336, 110, size=200)
                      + S.place(sym, cy=258, max_w=150, max_h=60))


def hand_two_lines(a, b, sym):
    return S.svg_wrap(T.txt(a, "Sacramento", 200, 128, 300, 108, size=200)
                      + T.txt(f"& {b}", "Sacramento", 200, 236, 320, 108, size=200)
                      + S.place(sym, cy=318, max_w=110, max_h=40))


def monogram_serif(upper=False, band=74, tilt=0, spacing=0):
    """Serif name in the same face as the H; tight band."""
    serif = "Playfair Display"
    size = 300
    x0, y0, x1, y1 = T.bbox("H", serif, size)
    base = 200 - (y0 + y1) / 2
    name = "HOFSTEE" if upper else "Hofstee"
    top, bot = 200 - band / 2, 200 + band / 2
    label = T.txt(name, serif, 200, 200, 262, band - 26, spacing=spacing, size=120)
    return S.svg_wrap(
        f'<text x="200" y="{base:.1f}" text-anchor="middle" font-family="{serif}" font-size="{size}" fill="{B}">H</text>'
        f'<g transform="rotate({tilt} 200 200)">'
        f'<rect x="-60" y="{top}" width="520" height="{band}" fill="{W}"/>'
        f'<line x1="66" y1="{top + 5}" x2="334" y2="{top + 5}" stroke="{B}" stroke-width="3"/>'
        f'<line x1="66" y1="{bot - 5}" x2="334" y2="{bot - 5}" stroke="{B}" stroke-width="3"/>'
        f'{label}</g>')


def run_set(fn, key, title, fname, seed0):
    tiles, labels = [], []
    for i, (a, b, sym) in enumerate(COUPLES):
        sv = fn(a, b, sym)
        (S.LASER / f"{key}_{a}_{b}.svg").write_text(sv)
        tiles.append(S.ornament(sv, seed=seed0 + i))
        labels.append(f"{a} & {b}")
    mono = monogram_serif()
    tiles.append(S.ornament(mono, seed=seed0 + 9))
    labels.append("Hofstee")
    K.sheet(tiles, labels, fname, title)


if __name__ == "__main__":
    run_set(arched, "arched", "Arched names — bigger", "16_set_arched_big.jpg", 300)
    run_set(hand_one_line, "handwritten_1line", "Handwritten — one line", "17_set_handwritten_one_line.jpg", 320)
    run_set(hand_two_lines, "handwritten_2line", "Handwritten — two lines", "18_set_handwritten_two_lines.jpg", 340)
    monos = [("Serif name · straight", monogram_serif()),
             ("Serif capitals · spaced", monogram_serif(upper=True, spacing=8)),
             ("Serif name · slight tilt", monogram_serif(tilt=-6))]
    t, l = [], []
    for i, (name, sv) in enumerate(monos):
        (S.LASER / f"monogram_hofstee_v3_{S.slug(name)}.svg").write_text(sv)
        t.append(S.ornament(sv, seed=360 + i))
        l.append(f"{i + 1} · {name}")
    K.sheet(t, l, "19_hofstee_monogram_v3.jpg", "Hofstee — name in matching serif, tighter band")
    print("done")
