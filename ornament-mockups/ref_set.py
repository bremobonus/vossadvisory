"""Set modelled on the user's photo reference: name on top, silhouette in the middle, name below.

Usage: python3 ref_set.py <fonts_dir> <out_dir>
"""
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import symbols as S  # noqa: E402
import styles as T  # noqa: E402
import knight as K  # noqa: E402
import arc_script as A  # noqa: E402

B, W = S.B, S.W
FAM = "Sacramento"


STITCH = f'fill="none" stroke="{W}" stroke-width="2" stroke-dasharray="4 3" stroke-linecap="round"'


def teddy():
    """Plush teddy: chunky limbs, stitched seams, belly patch, bow."""
    g = f"""<g fill="{B}">
      <circle cx="28" cy="24" r="16"/><circle cx="92" cy="24" r="16"/>
      <circle cx="60" cy="48" r="32"/>
      <ellipse cx="60" cy="100" rx="35" ry="32"/>
      <ellipse cx="22" cy="92" rx="14" ry="22" transform="rotate(35 22 92)"/>
      <ellipse cx="98" cy="92" rx="14" ry="22" transform="rotate(-35 98 92)"/>
      <ellipse cx="30" cy="124" rx="21" ry="15"/><ellipse cx="90" cy="124" rx="21" ry="15"/></g>
    <g fill="{W}"><circle cx="28" cy="24" r="7"/><circle cx="92" cy="24" r="7"/>
      <ellipse cx="60" cy="60" rx="14" ry="10"/><circle cx="47" cy="42" r="4"/><circle cx="73" cy="42" r="4"/>
      <circle cx="30" cy="125" r="8"/><circle cx="90" cy="125" r="8"/></g>
    <circle cx="60" cy="56" r="4.5" fill="{B}"/>
    <path d="M60 62 L60 67 M54 67 Q60 71 66 67" fill="none" stroke="{B}" stroke-width="2"/>
    <ellipse cx="60" cy="104" rx="18" ry="16" {STITCH}/>
    <path d="M60 16 L60 4" {STITCH}/>
    <path d="M46 80 L60 86 L74 80 L74 92 L60 86 L46 92 Z" fill="{B}" stroke="{W}" stroke-width="2.2" stroke-linejoin="round"/>
    <circle cx="60" cy="86" r="3.5" fill="{W}"/>"""
    return g, 120, 140


def rabbit():
    """Plush bunny, front facing: one floppy ear, round body, stitched seams, bow."""
    g = f"""<g fill="{B}">
      <ellipse cx="40" cy="30" rx="12" ry="31" transform="rotate(-10 40 30)"/>
      <path d="M68 46 Q70 6 88 4 Q104 6 100 22 Q94 40 80 50 Z"/>
      <circle cx="56" cy="70" r="30"/>
      <ellipse cx="56" cy="114" rx="34" ry="28"/>
      <ellipse cx="26" cy="106" rx="10" ry="16" transform="rotate(25 26 106)"/>
      <ellipse cx="86" cy="106" rx="10" ry="16" transform="rotate(-25 86 106)"/>
      <ellipse cx="34" cy="136" rx="16" ry="10"/><ellipse cx="78" cy="136" rx="16" ry="10"/></g>
    <g fill="{W}"><ellipse cx="40" cy="32" rx="5" ry="20" transform="rotate(-10 40 32)"/>
      <path d="M76 42 Q80 16 90 12 Q96 14 93 22 Q88 34 80 44 Z"/>
      <circle cx="45" cy="66" r="4"/><circle cx="67" cy="66" r="4"/>
      <circle cx="34" cy="137" r="6"/><circle cx="78" cy="137" r="6"/></g>
    <path d="M52 76 L60 76 L56 81 Z" fill="{W}"/>
    <path d="M56 81 L56 85 M50 86 Q56 90 62 86" fill="none" stroke="{W}" stroke-width="2"/>
    <ellipse cx="56" cy="118" rx="16" ry="14" {STITCH}/>
    <path d="M42 98 L56 104 L70 98 L70 110 L56 104 L42 110 Z" fill="{B}" stroke="{W}" stroke-width="2.2" stroke-linejoin="round"/>
    <circle cx="56" cy="104" r="3.5" fill="{W}"/>"""
    return g, 112, 146


def teddy_rabbit():
    tg, tw, th = teddy()
    rg, rw, rh = rabbit()
    return tg + f'<g transform="translate({tw + 18} -3)">{rg}</g>', tw + 18 + rw, max(th, rh)


def paddles():
    bx, by = 120, 16
    holes = "".join(f'<circle cx="{bx + 6.5 * __import__("math").cos(__import__("math").radians(a)):.1f}" '
                    f'cy="{by + 6.5 * __import__("math").sin(__import__("math").radians(a)):.1f}" r="1.7" fill="{W}"/>'
                    for a in range(0, 360, 60))
    return (S.paddle(-30, (120, 128)) + S.paddle(30, (120, 128))
            + f'<circle cx="{bx}" cy="{by}" r="12" fill="{B}"/>{holes}<circle cx="{bx}" cy="{by}" r="1.7" fill="{W}"/>'), 240, 130


def child_and_baby():
    """A young boy (hair, t-shirt, shorts, sneakers) walking hand in hand with a toddler in a onesie."""
    L = lambda x1, y1, x2, y2, w: (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{B}" '
                                   f'stroke-width="{w}" stroke-linecap="round"/>')
    boy = (f'<circle cx="36" cy="21" r="16" fill="{B}"/>'
           f'<path d="M19 18 Q20 2 38 3 Q52 3 54 16 Q46 10 40 12 Q30 8 19 18 Z" fill="{B}"/>'
           f'<path d="M46 4 Q52 0 50 8 Z" fill="{B}"/>'
           f'<rect x="31" y="34" width="10" height="8" fill="{B}"/>'
           f'<path d="M21 42 Q36 37 51 42 L59 55 L52 59 L50 56 L50 86 L22 86 L22 56 L20 59 L13 55 Z" fill="{B}"/>'
           + L(17, 56, 13, 82, 8) + L(55, 57, 75, 86, 8)
           + f'<path d="M22 85 L50 85 L52 106 L39 106 L36 96 L33 106 L20 106 Z" fill="{B}"/>'
           + L(28, 104, 21, 138, 10) + L(44, 104, 52, 136, 10)
           + f'<path d="M12 137 Q14 132 26 135 L30 141 Q30 145 24 145 L13 145 Q10 142 12 137 Z" fill="{B}"/>'
           f'<path d="M46 134 Q50 130 60 134 L65 139 Q65 143 59 143 L48 143 Q45 139 46 134 Z" fill="{B}"/>')
    tod = (f'<circle cx="91" cy="80" r="13" fill="{B}"/>'
           f'<path d="M86 66 Q92 60 96 67 Q91 64 86 66 Z" fill="{B}"/>'
           f'<path d="M80 95 Q91 89 102 95 L107 121 Q91 130 75 121 Z" fill="{B}"/>'
           + L(80, 98, 76, 88, 7) + L(102, 99, 107, 115, 7)
           + L(85, 123, 83, 141, 9) + L(97, 123, 100, 141, 9)
           + f'<ellipse cx="85" cy="145" rx="7" ry="4" fill="{B}"/><ellipse cx="102" cy="145" rx="7" ry="4" fill="{B}"/>')
    return boy + tod, 112, 150


COUPLES = [
    ("Lauren", "Amos", S.paw_single(), (58, 58)),
    ("Grace", "Mark", S.truck_trailer(), (170, 70)),
    ("Jill", "Chris", S.two_hummingbirds(), (180, 80)),
    ("Beth", "Alborz", paddles(), (150, 82)),
    ("Kirstin", "Phil", child_and_baby(), (100, 84)),
    ("Luca", "Kai", teddy_rabbit(), (130, 72)),
]


SIZE = min(T.fit(n, FAM, 236, 90, 200) for c in [("Lauren", "Amos"), ("Grace", "Mark"), ("Jill", "Chris"),
                                                   ("Beth", "Alborz"), ("Kirstin", "Phil"), ("Luca", "Kai")] for n in c)


ASIZE = SIZE + 4


def name(text, cy):
    el = T.txt(text, FAM, 200, cy, 400, 400, size=SIZE)
    # thicken the thin monoline script so it burns like the reference
    return el.replace(f'fill="{B}"', f'fill="{B}" stroke="{B}" stroke-width="2.4" stroke-linejoin="round"')


def thick(el):
    st = f'stroke="{B}" stroke-width="2.4" stroke-linejoin="round"'
    return el.replace(f'fill="{B}">', f'fill="{B}" {st}>').replace('<textPath ', f'<textPath fill="{B}" {st} ')


STYLE = {"fam": "Sacramento", "stroke": 2.4, "track": 3, "size": None}


def script_arc(text, r, y_ref, smile=False, size=None, parts=False, gap=None):
    """Script letters placed one by one along an arc.
    Spacing is measured at mid-letter height, so on the lower (smile) curve the letter tops
    don't crowd together and the capitals' swashes don't collide."""
    import math
    fam, track = STYLE["fam"], STYLE["track"]
    size = size or STYLE["size"] or ASIZE
    f = T.font(fam, size)
    cap = (STYLE.get("cap_gap", 0) if smile else 0) if gap is None else gap
    adv = [f.getlength(text[:i]) + track * i + (cap if i >= 1 else 0) for i in range(len(text) + 1)]
    total = adv[-1] - track
    comp = STYLE.get("comp", 1.0)
    r_eff = (r - 0.32 * size * comp) if smile else (r + 0.1 * size * comp)
    cx, cy = (200, y_ref + r) if not smile else (200, y_ref - r)
    sw = STYLE["stroke"]
    st = f'fill="{B}"' + (f' stroke="{B}" stroke-width="{sw}" stroke-linejoin="round"' if sw else "")
    out = []
    for i, ch in enumerate(text):
        mid = adv[i] + f.getlength(ch) / 2 - total / 2
        ang = mid / r_eff
        if smile:
            a = math.pi / 2 - ang
            rot = math.degrees(-ang)
        else:
            a = -math.pi / 2 + ang
            rot = math.degrees(ang)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-family="{fam}" font-size="{size}" {st} '
                   f'transform="rotate({rot:.2f} {x:.1f} {y:.1f})">{ch}</text>')
    return out if parts else "".join(out)


def _mask(body, px=800):
    import io
    import cairosvg
    import numpy as np
    from PIL import Image
    png = cairosvg.svg2png(bytestring=S.svg_wrap(body).encode(), output_width=px, output_height=px)
    return np.asarray(Image.open(io.BytesIO(png)).convert("L")) < 128


def clear_arc(text, r, y_ref, smile=False):
    """Same layout, but if the capital's flourish touches the next letters, push the rest of the
    word along the arc just far enough that nothing touches (lowercase joins are left alone)."""
    from scipy import ndimage as ndi
    for g in range(0, 40, 2):
        out = script_arc(text, r, y_ref, smile, parts=True, gap=g)
        capm = ndi.binary_dilation(_mask(out[0]), iterations=4)
        if not (capm & _mask("".join(out[1:]))).any():
            return "".join(out)
    return "".join(out)


def arc_design(a, b, sym, box, cy=210):
    return S.svg_wrap(clear_arc(a, 160, 128) + S.place(sym, cy=cy, max_w=box[0], max_h=box[1])
                      + clear_arc(b, 190, 318, smile=True))


def arc_design_old(a, b, sym, box):
    """Top name arches over, bottom name curves underneath, symbol small in the centre."""
    top = A.on_arc(a, 150, 128, max_deg=170, max_h=999, size=ASIZE)
    bot = A.on_arc(b, 150, 318, smile=True, max_deg=170, max_h=999, size=ASIZE)
    return A.wrap(thick(top) + S.place(sym, cy=210, max_w=box[0], max_h=box[1]) + thick(bot))


def design(a, b, sym, box):
    return S.svg_wrap(name(a, 104) + S.place(sym, cy=203, max_w=box[0], max_h=box[1]) + name(b, 302))


if __name__ == "__main__":
    SETS = [({"fam": "Sacramento", "stroke": 2.4, "track": 0, "size": None, "comp": 0.6, "cap_gap": 0},
             "refstyle_arc", "32_set_arced_original_font_fixed.jpg", "Original handwriting · arched · no overlaps")]
    for style, key, fname, title in SETS:
        STYLE.update(style)
        tiles, labels = [], []
        for i, (a, b, sym, box) in enumerate(COUPLES):
            sv = arc_design(a, b, sym, box)
            (S.LASER / f"{key}_{a}_{b}.svg").write_text(sv)
            tiles.append(S.ornament(sv, seed=600 + i))
            labels.append(f"{a} & {b}")
        K.sheet(tiles, labels, fname, title)
    print("done")
