"""Hofstee split monogram, round 4: straight band, script allowed over the lines, more formal/elegant.

Usage: python3 hofstee4.py <fonts_dir> <out_dir>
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


def formal(script="Great Vibes", serif="Playfair Display", weight=None, size=340, gap=100, name_h=None,
           name_w=None, double=False, line_w=2.2, overhang=30, knock=7):
    letter, _ = M.big_letter(serif, size, weight)
    x0, _, x1, _ = T.bbox("H", serif, size)
    lx0, lx1 = 200 - (x1 - x0) / 2 - overhang, 200 + (x1 - x0) / 2 + overhang
    top, bot = 200 - gap / 2, 200 + gap / 2
    ln = ""
    for y in (top, bot):
        ln += f'<line x1="{lx0:.1f}" y1="{y:.1f}" x2="{lx1:.1f}" y2="{y:.1f}" stroke="{B}" stroke-width="{line_w}"/>'
    if double:
        for y in (top + 6, bot - 6):
            ln += f'<line x1="{lx0 + 14:.1f}" y1="{y:.1f}" x2="{lx1 - 14:.1f}" y2="{y:.1f}" stroke="{B}" stroke-width="{line_w * 0.5:.2f}"/>'
    pad = 7 + (6 if double else 0)
    nh = gap - 2 * pad                       # whole word, loops and tails included, sits between the lines
    nw = (lx1 - lx0) - 24                    # and never runs past the ends of the lines
    name = T.txt("Hofstee", script, 200, 200, nw, nh, size=220)
    # white halo under the script: it may cross the lines and the H, but always cleanly
    halo = name.replace(f'fill="{B}"', f'fill="{W}" stroke="{W}" stroke-width="{knock}" stroke-linejoin="round"')
    body = letter + f'<rect x="0" y="{top:.1f}" width="400" height="{gap}" fill="{W}"/>' + ln + halo + name
    return S.svg_wrap(body)


VERSIONS = [
    ("1 · Great Vibes · classic", formal()),
    ("2 · Pinyon Script · copperplate", formal(script="Pinyon Script")),
    ("3 · Great Vibes · double rules", formal(double=True)),
    ("4 · Alex Brush · flowing", formal(script="Alex Brush")),
    ("5 · Parisienne · soft", formal(script="Parisienne")),
    ("6 · Roman H · Great Vibes", formal(serif="Cinzel", weight="700", size=310)),
    ("7 · Didone H · Pinyon Script", formal(serif="Abril Fatface", script="Pinyon Script", size=310)),
    ("8 · Allura · refined", formal(script="Allura")),
]

if __name__ == "__main__":
    dst = OUT.parent / "final" / "hofstee_formal"
    dst.mkdir(parents=True, exist_ok=True)
    tiles, labels, bw = [], [], []
    for i, (name, sv) in enumerate(VERSIONS):
        (dst / f"Hofstee_formal_{i + 1}.svg").write_text(sv)
        tiles.append(S.ornament(sv, seed=900 + i))
        labels.append(name)
        bw.append(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=sv.encode(), output_width=500,
                                                         output_height=500))).convert("RGB"))
    K.sheet(tiles[:4], labels[:4], "37_hofstee_formal_1-4.jpg", "Hofstee — formal & elegant (1–4)")
    K.sheet(tiles[4:], labels[4:], "38_hofstee_formal_5-8.jpg", "Hofstee — formal & elegant (5–8)")
    f = ImageFont.truetype(str(FONTS / "PlayfairDisplay.ttf"), 28)
    sheet = Image.new("RGB", (2000, 1100), "white")
    d = ImageDraw.Draw(sheet)
    for i, (im, lab) in enumerate(zip(bw, labels)):
        x, y = (i % 4) * 500, (i // 4) * 550
        sheet.paste(im, (x, y))
        d.text((x + 20, y + 500), lab, font=f, fill=(0, 0, 0))
    sheet.save(OUT / "39_hofstee_formal_bw.png")
    print("done")
