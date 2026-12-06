"""Hofstee split monogram, round 5: typeset (non-script) name inside the straight band.

Usage: python3 hofstee5.py <fonts_dir> <out_dir>
"""
import io
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import cairosvg  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import symbols as S  # noqa: E402
import styles as T  # noqa: E402
import knight as K  # noqa: E402
import mono12 as M  # noqa: E402

B, W = S.B, S.W
# measuring key -> (svg family, italic)
SVGFAM = {"Playfair Display Italic": ("Playfair Display", True), "Cormorant Upright": ("Cormorant Garamond", False)}


def name_svg(text, key, nw, nh, spacing=0, weight=None, stroke=0.0):
    sz = T.fit(text, key, nw, nh, 220, spacing)
    x0, y0, x1, y1 = T.bbox(text, key, sz, spacing)
    base = 200 - (y0 + y1) / 2
    cx = 200 + spacing / 2                   # the renderer adds letter-spacing after the last glyph too
    fam, ital = SVGFAM.get(key, (key, False))
    a = f' letter-spacing="{spacing}"' if spacing else ""
    a += f' font-weight="{weight}"' if weight else ""
    a += ' font-style="italic"' if ital else ""
    st = f' stroke="{B}" stroke-width="{stroke}" stroke-linejoin="round"' if stroke else ""
    return (f'<text x="{cx:.1f}" y="{base:.1f}" text-anchor="middle" font-family="{fam}" font-size="{sz}"'
            f'{a} fill="{B}"{st}>{text}</text>')


def formal(name_font="Playfair Display", text="Hofstee", serif="Playfair Display", weight=None, size=340,
           gap=96, fill=1.0, spacing=0, name_weight=None, stroke=0.0, double=False, line_w=2.2, overhang=30):
    letter, _ = M.big_letter(serif, size, weight)
    x0, _, x1, _ = T.bbox("H", serif, size)
    lx0, lx1 = 200 - (x1 - x0) / 2 - overhang, 200 + (x1 - x0) / 2 + overhang
    top, bot = 200 - gap / 2, 200 + gap / 2
    ln = ""
    for y in (top, bot):
        ln += f'<line x1="{lx0:.1f}" y1="{y:.1f}" x2="{lx1:.1f}" y2="{y:.1f}" stroke="{B}" stroke-width="{line_w}"/>'
    if double:
        for y in (top + 6, bot - 6):
            ln += (f'<line x1="{lx0 + 14:.1f}" y1="{y:.1f}" x2="{lx1 - 14:.1f}" y2="{y:.1f}" stroke="{B}" '
                   f'stroke-width="{line_w * 0.5:.2f}"/>')
    pad = 12 + (6 if double else 0)
    nh = (gap - 2 * pad) * fill
    nw = (lx1 - lx0) - 56
    name = name_svg(text, name_font, nw, nh, spacing, name_weight, stroke)
    body = letter + f'<rect x="0" y="{top:.1f}" width="400" height="{gap}" fill="{W}"/>' + ln + name
    return S.svg_wrap(body)


VERSIONS = [
    ("1 · Playfair · matching serif", formal()),
    ("2 · Playfair caps · spaced", formal(text="HOFSTEE", spacing=8, fill=0.72)),
    ("3 · Playfair Italic", formal(name_font="Playfair Display Italic")),
    ("4 · Garamond · classic book", formal(name_font="Cormorant Upright", stroke=0.9)),
    ("5 · Roman caps · double rules", formal(name_font="Cinzel", text="HOFSTEE", serif="Cinzel", weight="700",
                                             size=310, spacing=6, fill=0.8, stroke=1.2, double=True)),
    ("6 · Cinzel Decorative", formal(name_font="Cinzel Decorative", serif="Cinzel", weight="700", size=310,
                                     fill=0.9)),
    ("7 · Marcellus caps · engraved", formal(name_font="Marcellus", text="HOFSTEE", spacing=7, fill=0.72)),
    ("8 · Didone H · Garamond caps", formal(name_font="Cormorant Upright", text="HOFSTEE", serif="Abril Fatface",
                                            size=310, spacing=8, fill=0.72, stroke=0.9)),
]

if __name__ == "__main__":
    dst = OUT.parent / "final" / "hofstee_serif"
    dst.mkdir(parents=True, exist_ok=True)
    tiles, labels, bw = [], [], []
    for i, (name, sv) in enumerate(VERSIONS):
        (dst / f"Hofstee_serif_{i + 1}.svg").write_text(sv)
        tiles.append(S.ornament(sv, seed=950 + i))
        labels.append(name)
        bw.append(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=sv.encode(), output_width=500,
                                                         output_height=500))).convert("RGB"))
    K.sheet(tiles[:4], labels[:4], "40_hofstee_serif_1-4.jpg", "Hofstee — typeset name (1–4)")
    K.sheet(tiles[4:], labels[4:], "41_hofstee_serif_5-8.jpg", "Hofstee — typeset name (5–8)")
    f = ImageFont.truetype(str(FONTS / "PlayfairDisplay.ttf"), 28)
    sheet = Image.new("RGB", (2000, 1100), "white")
    d = ImageDraw.Draw(sheet)
    for i, (im, lab) in enumerate(zip(bw, labels)):
        x, y = (i % 4) * 500, (i // 4) * 550
        sheet.paste(im, (x, y))
        d.text((x + 20, y + 500), lab, font=f, fill=(0, 0, 0))
    sheet.save(OUT / "42_hofstee_serif_bw.png")
    print("done")
