"""Couple ornaments with a personal symbol between the names + Hofstee family crest.

Usage: python3 symbols.py <fonts_dir> <out_dir>
Each design is an SVG in a 400 x 400 space (face circle r~170 at 200,200),
saved to laser_files/ and burned onto a wood-slice mock-up.
"""
import io
import math
import re
import sys
from pathlib import Path

import cairosvg
import numpy as np
from PIL import Image, ImageFont

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import render as R  # noqa: E402
import knight as K  # noqa: E402

LASER = OUT / "laser_files"
LASER.mkdir(parents=True, exist_ok=True)
YEAR = "2026"
SCRIPT = str(FONTS / "GreatVibes-Regular.ttf")
B = "#000"
W = "#fff"


# ================================================================== symbols
# each returns (svg_group, width, height) drawn from (0,0)

def dog_sitting():
    g = f"""<g fill="{B}">
      <ellipse cx="40" cy="96" rx="30" ry="21"/>
      <path d="M18 112 L28 62 Q44 34 62 38 L72 62 L70 112 Z"/>
      <rect x="58" y="58" width="11" height="58" rx="5"/>
      <circle cx="68" cy="32" r="16"/>
      <ellipse cx="85" cy="38" rx="12" ry="7.5"/>
      <path d="M56 24 L60 1 L71 18 Z"/><path d="M67 18 L77 0 L81 22 Z"/>
      <ellipse cx="64" cy="116" rx="9" ry="4"/><ellipse cx="32" cy="116" rx="13" ry="4"/>
      <path d="M16 102 Q-6 88 7 66" fill="none" stroke="{B}" stroke-width="8" stroke-linecap="round"/>
    </g><circle cx="70" cy="28" r="2.6" fill="{W}"/>"""
    return g, 100, 120


def paw(cx, cy, s=1.0, rot=0):
    return (f'<g transform="translate({cx} {cy}) rotate({rot}) scale({s})" fill="{B}">'
            '<ellipse cx="0" cy="7" rx="10" ry="8.5"/>'
            '<ellipse cx="-12" cy="-6" rx="4.2" ry="5.6" transform="rotate(-25 -12 -6)"/>'
            '<ellipse cx="-4.5" cy="-13" rx="4.2" ry="5.8" transform="rotate(-8 -4.5 -13)"/>'
            '<ellipse cx="4.5" cy="-13" rx="4.2" ry="5.8" transform="rotate(8 4.5 -13)"/>'
            '<ellipse cx="12" cy="-6" rx="4.2" ry="5.6" transform="rotate(25 12 -6)"/></g>')


def paw_trail():
    g = "".join(paw(x, y, 0.95, 25) for x, y in ((18, 92), (55, 70), (95, 78), (132, 52), (172, 58), (205, 30)))
    return g, 225, 110


def paw_heart():
    heart = "M60 104 C20 74 0 52 0 32 C0 12 16 0 32 0 C44 0 54 7 60 18 C66 7 76 0 88 0 C104 0 120 12 120 32 C120 52 100 74 60 104 Z"
    g = (f'<path d="{heart}" fill="none" stroke="{B}" stroke-width="7" stroke-linejoin="round"/>'
         + paw(60, 46, 1.55))
    return g, 120, 106


def paw_single():
    return paw(50, 58, 2.9), 100, 110


def dog_head_line():
    """Front-facing dog head: pointy ears, long muzzle, big nose, tongue out."""
    g = f"""<g fill="none" stroke="{B}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round">
      <path d="M26 52 L16 4 Q40 12 50 30 Q60 27 70 30 Q80 12 104 4 L94 52 Q100 66 88 76 L80 98 Q74 110 60 110 Q46 110 40 98 L32 76 Q20 66 26 52 Z"/>
      <path d="M24 14 L38 34 M96 14 L82 34" stroke-width="3.5"/>
      <path d="M36 46 Q44 42 50 46 M70 46 Q76 42 84 46" stroke-width="3.5"/>
      <path d="M60 94 L60 100 M48 102 Q60 110 72 102"/>
    </g><g fill="{B}"><ellipse cx="44" cy="57" rx="5" ry="5.5"/><ellipse cx="76" cy="57" rx="5" ry="5.5"/>
      <path d="M47 82 Q60 76 73 82 Q71 94 60 96 Q49 94 47 82 Z"/>
      <path d="M53 106 Q52 124 60 127 Q68 124 67 106 Z"/></g>
    <path d="M60 108 L60 120" stroke="{W}" stroke-width="1.8"/>"""
    return g, 120, 128


def dog_head_solid():
    """Solid dog head silhouette, face in negative space."""
    g = f"""<path fill="{B}" d="M26 52 L14 0 Q40 10 50 28 Q60 25 70 28 Q80 10 106 0 L94 52 Q101 66 89 77 L81 100 Q74 113 60 113 Q46 113 39 100 L31 77 Q19 66 26 52 Z"/>
      <g fill="{W}"><path d="M22 12 L37 33 L30 40 Z"/><path d="M98 12 L83 33 L90 40 Z"/>
        <ellipse cx="44" cy="57" rx="7" ry="7"/><ellipse cx="76" cy="57" rx="7" ry="7"/>
        <path d="M44 74 Q60 68 76 74 L72 98 Q60 106 48 98 Z"/></g>
      <g fill="{B}"><circle cx="45" cy="58" r="4"/><circle cx="77" cy="58" r="4"/>
        <path d="M49 78 Q60 73 71 78 Q69 89 60 91 Q51 89 49 78 Z"/>
        <path d="M60 91 L60 97 M52 99 Q60 104 68 99" stroke="{B}" stroke-width="3" fill="none" stroke-linecap="round"/></g>
      <path d="M53 109 Q52 126 60 129 Q68 126 67 109 Z" fill="{B}"/>"""
    return g, 120, 130


def bone_paw():
    """Dog bone outline with a paw inside."""
    bone = ("M30 30 C30 10 6 8 6 26 C-6 30 -2 54 14 50 C18 52 26 50 30 48 L130 48 C134 50 142 52 146 50 "
            "C162 54 166 30 154 26 C154 8 130 10 130 30 Z")
    g = (f'<g transform="translate(0 0)"><path d="M30 26 C30 4 4 4 4 24 C-10 28 -6 58 14 54 C24 58 30 52 30 52 '
         f'L130 52 C130 52 136 58 146 54 C166 58 170 28 156 24 C156 4 130 4 130 26 Z" fill="none" stroke="{B}" '
         f'stroke-width="6" stroke-linejoin="round"/></g>' + paw(80, 31, 1.0))
    return g, 162, 62


def truck_trailer():
    g = f"""<g fill="{B}">
      <path d="M4 64 L4 46 Q5 38 14 37 L40 35 L55 14 Q58 11 63 11 L94 11 Q99 11 99 16 L99 35 L142 35 L142 64 Z"/>
      <rect x="2" y="56" width="10" height="7" rx="2"/>
      <path d="M142 54 L158 54" stroke="{B}" stroke-width="4"/>
      <path d="M156 64 L156 42 Q156 8 190 8 Q222 8 244 64 Z"/>
      <circle cx="31" cy="65" r="14"/><circle cx="118" cy="65" r="14"/><circle cx="200" cy="65" r="12"/>
    </g><g fill="{W}">
      <path d="M45 34 L58 18 L74 18 L74 34 Z"/><path d="M78 18 L94 18 L94 34 L78 34 Z"/>
      <circle cx="31" cy="65" r="5.5"/><circle cx="118" cy="65" r="5.5"/><circle cx="200" cy="65" r="4.5"/>
      <ellipse cx="184" cy="34" rx="12" ry="9"/>
      <rect x="208" y="30" width="5" height="22" rx="2"/>
    </g><path d="M0 81 L250 81" stroke="{B}" stroke-width="2.5"/>"""
    return g, 250, 84


def hummingbird(mirror=False):
    """Hovering hummingbird, body tilted head-up, long fine beak, swept wings."""
    body = f"""<g fill="{B}">
      <ellipse cx="50" cy="58" rx="23" ry="9.5" transform="rotate(-38 50 58)"/>
      <circle cx="67" cy="40" r="9"/>
      <path d="M56 50 Q36 18 8 4 Q34 26 48 56 Z"/>
      <path d="M60 46 Q50 14 34 0 Q48 26 52 52 Z"/>
      <path d="M38 70 L22 100 L33 82 L32 104 L44 72 Z"/>
    </g><path d="M74 36 Q90 28 108 22" stroke="{B}" stroke-width="2.4" fill="none" stroke-linecap="round"/>
    <circle cx="69" cy="38" r="2" fill="{W}"/>"""
    if mirror:
        return f'<g transform="translate(110 0) scale(-1 1)">{body}</g>'
    return body


def two_hummingbirds():
    flower = (f'<g transform="translate(120 62)" fill="{B}">'
              + "".join(f'<ellipse cx="0" cy="-9" rx="5" ry="9" transform="rotate({k * 72})"/>' for k in range(5))
              + f'<circle r="4.5" fill="{W}"/></g>'
              f'<path d="M120 74 Q116 94 122 112" stroke="{B}" stroke-width="3" fill="none"/>'
              f'<path d="M118 94 Q106 90 103 80 Q115 82 118 94 Z" fill="{B}"/>'
              f'<path d="M121 102 Q133 98 136 88 Q124 90 121 102 Z" fill="{B}"/>')
    g = (hummingbird() + f'<g transform="translate(130 0)">{hummingbird(True)}</g>' + flower)
    return g, 240, 112


def soccer_ball(cx, cy, r):
    def pent(x, y, s, rot=0):
        return "M" + " L".join(
            f"{x + s * math.cos(math.radians(rot - 90 + 72 * k)):.1f} {y + s * math.sin(math.radians(rot - 90 + 72 * k)):.1f}"
            for k in range(5)) + " Z"
    edge, spokes = "", ""
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        ex, ey = cx + r * 1.02 * math.cos(a), cy + r * 1.02 * math.sin(a)
        edge += f'<path d="{pent(ex, ey, r * 0.40, 72 * k + 36)}"/>'
        spokes += (f'<line x1="{cx + r * 0.34 * math.cos(a):.1f}" y1="{cy + r * 0.34 * math.sin(a):.1f}" '
                   f'x2="{cx + r * 0.66 * math.cos(a):.1f}" y2="{cy + r * 0.66 * math.sin(a):.1f}"/>')
        b = math.radians(-90 + 72 * k + 36)
        spokes += (f'<line x1="{cx + r * 0.62 * math.cos(a):.1f}" y1="{cy + r * 0.62 * math.sin(a):.1f}" '
                   f'x2="{cx + r * 0.80 * math.cos(b):.1f}" y2="{cy + r * 0.80 * math.sin(b):.1f}"/>'
                   f'<line x1="{cx + r * 0.80 * math.cos(b):.1f}" y1="{cy + r * 0.80 * math.sin(b):.1f}" '
                   f'x2="{cx + r * 1.0 * math.cos(b):.1f}" y2="{cy + r * 1.0 * math.sin(b):.1f}"/>')
    cid = f"sb{int(cx)}{int(cy)}"
    return (f'<defs><clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{W}"/>'
            f'<g clip-path="url(#{cid})" fill="{B}">{edge}</g>'
            f'<path d="{pent(cx, cy, r * 0.36, 36)}" fill="{B}"/>'
            f'<g stroke="{B}" stroke-width="2.4" clip-path="url(#{cid})">{spokes}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{B}" stroke-width="3.5"/>')


def paddle(rot, pivot=(120, 112)):
    """Pickleball paddle, handle end at pivot, rotated about it."""
    px, py = pivot
    return (f'<g transform="translate({px} {py}) rotate({rot})">'
            f'<rect x="-25" y="-112" width="50" height="62" rx="21" fill="{B}"/>'
            f'<rect x="-20" y="-107" width="40" height="52" rx="17" fill="none" stroke="{W}" stroke-width="2"/>'
            f'<rect x="-6.5" y="-52" width="13" height="40" rx="4" fill="{B}"/>'
            f'<path d="M-6 -42 L6 -46 M-6 -33 L6 -37 M-6 -24 L6 -28" stroke="{W}" stroke-width="1.6"/></g>')


def pickleball_soccer():
    bx, by = 120, 18
    holes = "".join(f'<circle cx="{bx + 6.5 * math.cos(math.radians(a)):.1f}" cy="{by + 6.5 * math.sin(math.radians(a)):.1f}" r="1.7" fill="{W}"/>'
                    for a in range(0, 360, 60)) + f'<circle cx="{bx}" cy="{by}" r="1.7" fill="{W}"/>'
    g = (paddle(-34) + paddle(34)
         + f'<circle cx="{bx}" cy="{by}" r="12" fill="{B}"/>{holes}'
         + soccer_ball(120, 88, 24))
    return g, 240, 114


def boy_and_baby():
    g = f"""<g stroke="{B}" stroke-linecap="round" fill="none">
      <path d="M40 32 L40 62" stroke-width="13"/>
      <path d="M40 62 L29 96 M40 62 L54 93" stroke-width="9"/>
      <path d="M29 96 L22 97 M54 93 L61 96" stroke-width="7"/>
      <path d="M40 38 L27 58 M40 38 L60 54" stroke-width="7"/>
      <path d="M80 62 L80 80" stroke-width="12"/>
      <path d="M80 80 L74 98 M80 80 L87 97" stroke-width="7"/>
      <path d="M80 64 L62 55 M80 64 L91 74" stroke-width="6"/>
    </g><g fill="{B}"><circle cx="40" cy="17" r="12"/><circle cx="80" cy="50" r="10"/>
      <path d="M28 10 Q40 0 52 10 Q46 6 40 7 Q34 6 28 10 Z"/>
      <path d="M74 44 Q80 37 86 44 Q82 40 80 41 Z"/></g>
    <path d="M0 101 L120 101" stroke="{B}" stroke-width="2.5"/>"""
    return g, 120, 102


# ================================================================== layout
_measure_cache = {}


def text_width(text, size, path=SCRIPT):
    f = _measure_cache.setdefault((path, size), ImageFont.truetype(path, size))
    b = f.getbbox(text)
    return b[2] - b[0]


def name_text(text, y, max_w=270, size=58, family="Great Vibes"):
    while size > 20 and text_width(text, size) > max_w:
        size -= 2
    return (f'<text x="200" y="{y}" text-anchor="middle" font-family="{family}" '
            f'font-size="{size}" fill="{B}">{text}</text>')


def place(sym, cx=200, cy=196, max_w=230, max_h=108):
    g, w, h = sym
    s = min(max_w / w, max_h / h)
    return f'<g transform="translate({cx - w * s / 2:.1f} {cy - h * s / 2:.1f}) scale({s:.3f})">{g}</g>'


def couple_svg(a, b, sym, year=False):
    """Big names top and bottom, small symbol accent between them."""
    parts = [name_text(a, 148, max_w=290, size=94), place(sym, cy=210, max_w=124, max_h=48),
             name_text(b, 314, max_w=290, size=94)]
    if year:
        parts.append(f'<text x="200" y="338" text-anchor="middle" font-family="Playfair Display" '
                     f'font-size="17" letter-spacing="3" fill="{B}">{YEAR}</text>')
    return svg_wrap("".join(parts))


def svg_wrap(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="100mm" height="100mm" viewBox="0 0 400 400">'
            f'<rect width="400" height="400" fill="{W}"/>{body}</svg>')


# ================================================================== split monogram
def monogram_svg(name="Hofstee", letter="H", tilt=-7, serif="Playfair Display", weight="400",
                 band_h=64, size=300):
    """Big serif initial, broken by a band carrying the name in script (split monogram)."""
    cap = 0.71 * size
    base = 200 + cap / 2
    nm = name_text(name, 0, max_w=300, size=96)
    nm = nm.replace('y="0"', 'y="22"')
    return svg_wrap(
        f'<text x="200" y="{base:.0f}" text-anchor="middle" font-family="{serif}" font-weight="{weight}" '
        f'font-size="{size}" fill="{B}">{letter}</text>'
        f'<g transform="rotate({tilt} 200 200)">'
        f'<rect x="-50" y="{200 - band_h / 2}" width="500" height="{band_h}" fill="{W}"/>'
        f'<line x1="{70}" y1="{200 - band_h / 2 + 6}" x2="{340}" y2="{200 - band_h / 2 + 6}" stroke="{B}" stroke-width="3"/>'
        f'<line x1="{60}" y1="{200 + band_h / 2 - 6}" x2="{330}" y2="{200 + band_h / 2 - 6}" stroke="{B}" stroke-width="3"/>'
        f'<g transform="translate(0 {200 - 10})">{nm}</g></g>')


# ================================================================== crest
def letters_on_arc(text, cx, cy, r, start, end, size, family="Cinzel", flip=False):
    n = len(text)
    out = []
    for i, ch in enumerate(text):
        t = (i + 0.5) / n
        a = math.radians(start + (end - start) * t)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        rot = math.degrees(a) + (90 if not flip else -90)
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-weight="700" font-size="{size}" '
                   f'text-anchor="middle" dominant-baseline="middle" fill="{B}" '
                   f'transform="rotate({rot:.1f} {x:.1f} {y:.1f})">{ch}</text>')
    return "".join(out)


SHIELD = "M140 120 L260 120 L260 200 Q260 250 200 282 Q140 250 140 200 Z"


def shield(inner_h=True, chevron=True, x=0, y=0, s=1.0):
    g = [f'<path d="{SHIELD}" fill="{W}" stroke="{B}" stroke-width="6" stroke-linejoin="round"/>',
         f'<path d="M150 130 L250 130 L250 200 Q250 243 200 270 Q150 243 150 200 Z" fill="none" stroke="{B}" stroke-width="2"/>']
    if chevron:
        g.append(f'<path d="M150 236 L200 186 L250 236 L250 218 L200 168 L150 218 Z" fill="{B}"/>')
    if inner_h:
        g.append(f'<text x="200" y="168" text-anchor="middle" font-family="Cinzel" font-weight="700" '
                 f'font-size="52" fill="{B}">H</text>')
    for sx in (168, 232):
        g.append(R_star(sx, 252 if not chevron else 145, 6))
    return f'<g transform="translate({x} {y}) scale({s})">{"".join(g)}</g>'


def R_star(cx, cy, r):
    pts = " ".join(f"{cx + r * (1 if k % 2 == 0 else 0.42) * math.cos(math.radians(-90 + 36 * k)):.1f},"
                   f"{cy + r * (1 if k % 2 == 0 else 0.42) * math.sin(math.radians(-90 + 36 * k)):.1f}" for k in range(10))
    return f'<polygon points="{pts}" fill="{B}"/>'


def banner(y, text, w=230, size=26):
    x0, x1 = 200 - w / 2, 200 + w / 2
    return (f'<path d="M{x0 - 22} {y + 4} L{x0} {y - 2} L{x0} {y + 28} L{x0 - 22} {y + 34} L{x0 - 12} {y + 19} Z" fill="{B}"/>'
            f'<path d="M{x1 + 22} {y + 4} L{x1} {y - 2} L{x1} {y + 28} L{x1 + 22} {y + 34} L{x1 + 12} {y + 19} Z" fill="{B}"/>'
            f'<path d="M{x0} {y - 2} Q200 {y - 14} {x1} {y - 2} L{x1} {y + 28} Q200 {y + 16} {x0} {y + 28} Z" '
            f'fill="{W}" stroke="{B}" stroke-width="4"/>'
            f'<text x="200" y="{y + 19}" text-anchor="middle" font-family="Cinzel" font-weight="700" '
            f'font-size="{size}" letter-spacing="3" fill="{B}">{text}</text>')


def mantling():
    leaf = ("M150 128 C120 118 100 130 96 156 C92 180 108 196 104 216 C120 200 112 180 120 168 "
            "C126 186 118 206 128 222 C136 200 130 184 138 170 C144 186 142 200 148 210 "
            "C152 190 146 160 150 140 Z")
    curl = "M104 216 C92 232 104 248 120 240 C130 234 124 222 116 226"
    return (f'<path d="{leaf}" fill="{B}"/><path d="{curl}" fill="none" stroke="{B}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="{K.mirror(leaf)}" fill="{B}"/>'
            f'<path d="{K.mirror(curl)}" fill="none" stroke="{B}" stroke-width="5" stroke-linecap="round"/>')


def helm(cx=200, cy=88, s=0.17):
    eng, _, _ = K.style_reverse()
    return (f'<g transform="translate({cx} {cy}) scale({s}) translate(-200 -265)">'
            f'<defs><clipPath id="lc"><path d="{K.LOWER}"/></clipPath></defs>{eng}</g>')


def laurel(side=1, cx=200, cy=205, r=118, a0=105, a1=215):
    """A laurel branch arcing up one side (side=1 right, -1 left)."""
    out = []
    pts = []
    for i in range(10):
        t = i / 9
        a = math.radians(a0 + (a1 - a0) * t)
        x = cx - side * r * math.cos(a)
        y = cy - r * math.sin(a) * -1
        pts.append((x, y))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" fill="none" stroke="{B}" stroke-width="3"/>')
    for i in range(1, 10):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for sgn in (-1, 1):
            rot = ang + sgn * 40
            lx = x1 + 9 * math.cos(math.radians(rot))
            ly = y1 + 9 * math.sin(math.radians(rot))
            out.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="10" ry="4.2" '
                       f'transform="rotate({rot:.1f} {lx:.1f} {ly:.1f})" fill="{B}"/>')
    return "".join(out)


def crest_heraldic():
    """Helm + mantling + shield + banner."""
    body = (laurel(1, cy=200, r=96, a0=-60, a1=60) + laurel(-1, cy=200, r=96, a0=-60, a1=60) + helm(200, 92) + shield() + banner(290, "HOFSTEE"))
    return svg_wrap(f'<g transform="translate(200 210) scale(0.95) translate(-200 -205)">{body}</g>')


def crest_seal():
    body = (f'<circle cx="200" cy="200" r="158" fill="none" stroke="{B}" stroke-width="6"/>'
            f'<circle cx="200" cy="200" r="148" fill="none" stroke="{B}" stroke-width="2"/>'
            f'<circle cx="200" cy="200" r="104" fill="none" stroke="{B}" stroke-width="2"/>'
            + letters_on_arc("HOFSTEE", 200, 200, 126, -150, -30, 30)
            + letters_on_arc("FAMILY", 200, 200, 126, 140, 40, 22, flip=True)
            + R_star(78, 205, 7) + R_star(322, 205, 7)
            + f'<g transform="translate(200 206) scale(0.62) translate(-200 -200)">{shield()}</g>')
    return svg_wrap(body)


def crest_swords():
    sword = lambda rot: (f'<g transform="rotate({rot} 200 200)" fill="{B}">'
                         f'<path d="M196 60 L204 60 L204 270 L200 284 L196 270 Z"/>'
                         f'<rect x="178" y="270" width="44" height="8" rx="3"/>'
                         f'<rect x="196" y="278" width="8" height="26" rx="2"/>'
                         f'<circle cx="200" cy="310" r="7"/></g>')
    body = (sword(40) + sword(-40)
            + f'<g transform="translate(0 -14)">{shield(chevron=False)}</g>'
            + banner(282, "HOFSTEE", w=210, size=24)
            + R_star(170, 98, 7) + R_star(200, 90, 9) + R_star(230, 98, 7))
    return svg_wrap(body)


# ================================================================== render
def mask_from_svg(svg_text, px):
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=px, output_height=px)
    g = np.asarray(Image.open(io.BytesIO(png)).convert("L"), np.float32) / 255
    return 1 - g


def ornament(svg_text, seed, S=900):
    wood, geo = R.wood_slice(S, seed)
    px = int(geo["R"] * 0.80 * 2 * 400 / 340)
    m = mask_from_svg(svg_text, px)
    full = np.zeros((S, S), np.float32)
    ox = int(geo["cx"] - px / 2)
    oy = int(geo["cy"] - px / 2)
    full[oy:oy + px, ox:ox + px] = m[:S - oy, :S - ox]
    piece = R.burn(wood, Image.fromarray((full * 255).astype(np.uint8)))
    return K.finish(piece, top_y=int(geo["cy"] - geo["R"] * 0.74), cx=S // 2)


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")


if __name__ == "__main__":
    couples = [
        ("Lauren", "Amos", dog_sitting(), "dog"),
        ("Grace", "Mark", truck_trailer(), "truck & teardrop trailer"),
        ("Jill", "Chris", two_hummingbirds(), "hummingbirds"),
        ("Beth", "Alborz", pickleball_soccer(), "pickleball & soccer"),
        ("Kirstin", "Phil", boy_and_baby(), "boy & baby"),
    ]
    tiles, labels = [], []
    for i, (a, b, sym, what) in enumerate(couples):
        sv = couple_svg(a, b, sym)
        (LASER / f"symbol_{slug(a)}_{slug(b)}.svg").write_text(sv)
        tiles.append(ornament(sv, seed=100 + i))
        labels.append(f"{a} & {b} · {what}")
    from styles import monogram
    cr = monogram()
    (LASER / "monogram_hofstee.svg").write_text(cr)
    tiles.append(ornament(cr, seed=110))
    labels.append("Hofstee · split monogram")
    K.sheet(tiles, labels, "09_symbols_full_set.jpg", "Names with symbols — full set")

    dogs = [("Sitting dog", dog_sitting()), ("Dog head, line", dog_head_line()),
            ("Head, solid", dog_head_solid()), ("Paw trail", paw_trail()),
            ("Paw in heart", paw_heart()), ("Bone & paw", bone_paw())]
    t2, l2 = [], []
    for i, (name, sym) in enumerate(dogs):
        sv = couple_svg("Lauren", "Amos", sym)
        (LASER / f"symbol_Lauren_Amos_{slug(name)}.svg").write_text(sv)
        t2.append(ornament(sv, seed=120 + i))
        l2.append(f"{i + 1} · {name}")
    K.sheet(t2, l2, "10_amos_lauren_dog_options.jpg", "Lauren & Amos — dog symbol options")

    crests = [("Helm & laurel", crest_heraldic()), ("Round seal", crest_seal()),
              ("Crossed swords", crest_swords())]
    t3, l3 = [], []
    for i, (name, sv) in enumerate(crests):
        (LASER / f"crest_hofstee_{slug(name)}.svg").write_text(sv)
        t3.append(ornament(sv, seed=130 + i))
        l3.append(f"{i + 1} · {name}")
    K.sheet(t3, l3, "11_hofstee_crest_options.jpg", "Hofstee family crest — options")
    monos = [("Tilted, classic serif", monogram_svg()),
             ("Straight band", monogram_svg(tilt=0)),
             ("Tilted, Roman capital", monogram_svg(serif="Cinzel", weight="700", size=280))]
    t4, l4 = [], []
    for i, (name, sv) in enumerate(monos):
        (LASER / f"monogram_hofstee_{slug(name)}.svg").write_text(sv)
        t4.append(ornament(sv, seed=140 + i))
        l4.append(f"{i + 1} · {name}")
    K.sheet(t4, l4, "12_hofstee_monogram_options.jpg", "Hofstee split monogram — options")
    print("done")
