"""Hofstee — final shortlist: best split monograms plus designs that match the couples' set.

Usage: python3 hofstee3.py <fonts_dir> <out_dir>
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
import hofstee2 as H2  # noqa: E402
import ref_set as R  # noqa: E402

B, W = S.B, S.W
R.STYLE.update({"fam": "Sacramento", "stroke": 2.4, "track": 0, "size": None, "comp": 0.6, "cap_gap": 0})


def name_only():
    """Just the name, big, gently arched — same handwriting as the couples."""
    R.STYLE["size"] = 104
    sv = S.svg_wrap(R.clear_arc("Hofstee", 260, 225))
    R.STYLE["size"] = None
    return sv


def h_with_name_under():
    letter, _ = M.big_letter("Playfair Display", 200, cy=150)
    return S.svg_wrap(letter + R.clear_arc("Hofstee", 210, 300, smile=True))


def name_over_h():
    letter, _ = M.big_letter("Playfair Display", 190, cy=262)
    return S.svg_wrap(R.clear_arc("Hofstee", 170, 120) + letter)


V = dict(H2.VERSIONS)
SHORTLIST = [
    ("A · Split H · tilted", V["Matching script · tilted"]),
    ("B · Split H · straight", V["Matching script · straight"]),
    ("C · Split H · arched band", V["Matching script · arched band"]),
    ("D · Split H · bold", V["Matching script · bold H"]),
    ("E · Name only · arched", name_only()),
    ("F · Big H · name curved under", h_with_name_under()),
    ("G · Name arched over H", name_over_h()),
    ("H · Split H · formal script", V["Formal script · tidy lines"]),
]

if __name__ == "__main__":
    dst = OUT.parent / "final" / "hofstee_options"
    dst.mkdir(parents=True, exist_ok=True)
    tiles, labels, bw = [], [], []
    for i, (name, sv) in enumerate(SHORTLIST):
        key = name.split(" · ")[0]
        (dst / f"Hofstee_{key}.svg").write_text(sv)
        tiles.append(S.ornament(sv, seed=800 + i))
        labels.append(name)
        png = cairosvg.svg2png(bytestring=sv.encode(), output_width=500, output_height=500)
        bw.append(Image.open(io.BytesIO(png)).convert("RGB"))
    K.sheet(tiles[:4], labels[:4], "34_hofstee_shortlist_A-D.jpg", "Hofstee — pick one (A–D)")
    K.sheet(tiles[4:], labels[4:], "35_hofstee_shortlist_E-H.jpg", "Hofstee — pick one (E–H)")
    f = ImageFont.truetype(str(FONTS / "PlayfairDisplay.ttf"), 30)
    sheet = Image.new("RGB", (2000, 1100), "white")
    d = ImageDraw.Draw(sheet)
    for i, (im, lab) in enumerate(zip(bw, labels)):
        x, y = (i % 4) * 500, (i // 4) * 550
        sheet.paste(im, (x, y))
        d.text((x + 20, y + 500), lab, font=f, fill=(0, 0, 0))
    sheet.save(OUT / "36_hofstee_shortlist_bw.png")
    print("done")
