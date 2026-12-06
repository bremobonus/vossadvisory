"""Dog portrait in a red/black/cream propaganda-poster style + wood-burn versions.

Usage: python3 dog_poster.py <fonts_dir> <out_dir> [TOP TEXT] [BOTTOM TEXT]
Original lettering only (no third-party logos or wordmarks).
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
TOP = sys.argv[3] if len(sys.argv) > 3 else "WALKS · TREATS · NAPS"
BOTTOM = sys.argv[4] if len(sys.argv) > 4 else "GOOD BOY"
sys.argv = sys.argv[:3]
import render as R  # noqa: E402
import knight as K  # noqa: E402
import dog as D  # noqa: E402

BLACK = np.array([22, 20, 20], np.float32)
RED = np.array([206, 44, 38], np.float32)
RED2 = np.array([232, 96, 62], np.float32)
CREAM = np.array([240, 228, 196], np.float32)
ANTON = str(FONTS / "Anton.ttf")


def tones(g, m):
    """0 = cream, 1 = red, 2 = black.  Smoothed so shapes read like a screen print."""
    s = ndi.median_filter(ndi.gaussian_filter(g, 5), size=9)
    t = np.zeros(s.shape, np.uint8)
    t[s < 0.50] = 1
    t[s < 0.30] = 2
    # clean tiny specks
    for v in (1, 2):
        mk = ndi.binary_opening(t == v, iterations=5)
        t[(t == v) & ~mk] = v - 1
    # midtone line hatching (classic poster shading): red stripes, not solid
    H, W = t.shape
    yy, xx = np.mgrid[0:H, 0:W]
    stripes = ((xx + yy) // 7) % 2 == 0
    hatch_zone = (s >= 0.40) & (t == 1)
    t[hatch_zone & ~stripes] = 0
    t[~m] = 255
    return t


def sunburst(W, H, cx, cy, n=36):
    yy, xx = np.mgrid[0:H, 0:W]
    a = np.arctan2(yy - cy, xx - cx)
    k = (np.floor((a + math.pi) / (2 * math.pi) * n)).astype(int) % 2
    return k


def pattern(W, H, s=28):
    """Scallop pattern for the cream border."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    row = (yy // s).astype(int)
    x = (xx + (row % 2) * s / 2) % s - s / 2
    y = yy % s
    d = np.hypot(x, y - s)
    return (np.abs(d - s * 0.62) < 1.6)


def poster(g, m, W=1200, H=1600):
    img = np.zeros((H, W, 3), np.float32) + CREAM
    # border pattern
    pat = pattern(W, H)
    img[pat] = img[pat] * 0.55 + RED * 0.45
    # inner panel with sunburst
    bx0, by0, bx1, by1 = 60, 150, W - 60, H - 250
    cy = by0 + (by1 - by0) * 0.42
    sb = sunburst(W, H, W / 2, cy)
    panel = np.zeros((H, W), bool)
    panel[by0:by1, bx0:bx1] = True
    img[panel & (sb == 0)] = RED
    img[panel & (sb == 1)] = RED2
    # dog
    t = tones(g, m)
    ys, xs = np.where(m)
    t = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    mm = (t != 255)
    th = int((by1 - by0) * 0.98)
    tw = int(th * t.shape[1] / t.shape[0])
    if tw > (bx1 - bx0) * 0.98:
        tw = int((bx1 - bx0) * 0.98)
        th = int(tw * t.shape[0] / t.shape[1])
    tI = np.asarray(Image.fromarray(t).resize((tw, th), Image.NEAREST))
    mI = np.asarray(Image.fromarray((mm * 255).astype(np.uint8)).resize((tw, th), Image.BILINEAR)) > 127
    ox, oy = (W - tw) // 2, by1 - th
    # thick black + cream outline
    full_m = np.zeros((H, W), bool)
    full_m[oy:oy + th, ox:ox + tw] = mI
    out1 = ndi.binary_dilation(full_m, iterations=14) & panel
    out2 = ndi.binary_dilation(full_m, iterations=7) & panel
    img[out1] = BLACK
    img[out2] = CREAM
    region = img[oy:oy + th, ox:ox + tw]
    for v, col in ((0, CREAM), (1, RED), (2, BLACK)):
        region[(tI == v) & mI] = col
    # panel frame
    d = Image.fromarray(img.astype(np.uint8))
    dr = ImageDraw.Draw(d)
    dr.rectangle([bx0, by0, bx1, by1], outline=tuple(BLACK.astype(int)), width=10)
    # top text band
    f = ImageFont.truetype(ANTON, 64)
    R.text_c(dr, (W / 2, 96), TOP, f, fill=tuple(BLACK.astype(int)))
    # bottom banner
    dr.rectangle([60, H - 225, W - 60, H - 60], fill=tuple(BLACK.astype(int)))
    dr.rectangle([80, H - 205, W - 80, H - 80], outline=tuple(CREAM.astype(int)), width=4)
    fb = R.fit_font(ANTON, BOTTOM, W - 260, 150, dr)
    R.text_c(dr, (W / 2, H - 142), BOTTOM, fb, fill=tuple(CREAM.astype(int)))
    for x in (130, W - 130):
        star = [(x + 26 * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.42),
                 H - 142 - 26 * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.42))
                for k in range(10)]
        dr.polygon(star, fill=tuple(RED.astype(int)))
    return d


def burn_map(poster_img):
    """Colour poster -> burn depth: black=full, red=medium, light red=light, cream=none."""
    a = np.asarray(poster_img, np.float32)
    def near(c):
        return np.linalg.norm(a - c, axis=-1)
    dists = np.stack([near(CREAM), near(RED2), near(RED), near(BLACK)])
    idx = np.argmin(dists, 0)
    lv = np.array([0.0, 0.28, 0.55, 1.0], np.float32)
    return lv[idx]


def wood_tag(burn, seed=71):
    H, W = burn.shape
    wood = K.plywood(W, H, seed)
    wood = R.burn(wood, D.to_L(burn))
    # rounded-rect tag with charred edge
    mk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mk).rounded_rectangle([4, 4, W - 5, H - 5], radius=60, fill=255)
    m = np.asarray(mk) > 0
    edge = m & ~ndi.binary_erosion(m, iterations=5)
    arr = np.asarray(wood, np.float32).copy()
    arr[..., :3] *= (1 - 0.6 * edge[..., None])
    arr[..., 3] = m * 255
    piece = Image.fromarray(arr.astype(np.uint8), "RGBA").resize((int(W * 0.6), int(H * 0.6)), Image.LANCZOS)
    return K.finish(piece, top_y=16, cx=piece.width // 2)


def slice_version(g, m, seed=72):
    """Round slice: poster-tone dog over a sunburst, name banner."""
    S = 900
    wood, geo = R.wood_slice(S, seed)
    cx, cy, Rr = geo["cx"], geo["cy"], geo["R"] * 0.86
    yy, xx = np.mgrid[0:S, 0:S]
    face = ((xx - cx) / geo["aspect"]) ** 2 + (yy - cy) ** 2 <= Rr ** 2
    burn = np.zeros((S, S), np.float32)
    sb = sunburst(S, S, cx, cy - Rr * 0.1, n=28)
    burn[face & (sb == 0)] = 0.30
    t = tones(g, m)
    ys, xs = np.where(m)
    t = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    th = int(Rr * 1.55)
    tw = int(th * t.shape[1] / t.shape[0])
    tI = np.asarray(Image.fromarray(t).resize((tw, th), Image.NEAREST))
    ox, oy = int(cx - tw / 2), int(cy - Rr * 0.82)
    fm = np.zeros((S, S), bool)
    fm[oy:oy + th, ox:ox + tw] = tI != 255
    fm &= face
    burn[ndi.binary_dilation(fm, iterations=10) & face] = 1.0
    burn[ndi.binary_dilation(fm, iterations=5) & face] = 0.0
    reg = burn[oy:oy + th, ox:ox + tw]
    sub = fm[oy:oy + th, ox:ox + tw]
    for v, lvl in ((0, 0.0), (1, 0.55), (2, 1.0)):
        reg[(tI == v) & sub] = lvl
    # banner
    bimg = Image.fromarray((burn * 255).astype(np.uint8))
    dr = ImageDraw.Draw(bimg)
    by = cy + Rr * 0.55
    dr.rectangle([cx - Rr * 0.72, by - Rr * 0.16, cx + Rr * 0.72, by + Rr * 0.16], fill=255)
    fb = R.fit_font(ANTON, BOTTOM, Rr * 1.3, int(Rr * 0.24), dr)
    R.text_c(dr, (cx, by), BOTTOM, fb, fill=0)
    burn = np.asarray(bimg, np.float32) / 255 * face
    piece = R.burn(wood, D.to_L(burn))
    return K.finish(piece, top_y=int(geo["cy"] - geo["R"] * 0.74), cx=S // 2), burn


if __name__ == "__main__":
    g, m = D.load()
    p = poster(g, m)
    p.save(OUT / "06_dog_poster_style.jpg", quality=93)
    burn = burn_map(p)
    D.save_engrave_png(burn, D.LASER / "dog_poster_tag_engrave.png", width_mm=75)
    tag = wood_tag(burn)
    sl, sburn = slice_version(g, m)
    D.save_engrave_png(sburn, D.LASER / "dog_poster_slice_engrave.png", width_mm=80)
    # comparison sheet: poster | tag | slice
    pp = p.convert("RGBA").resize((int(p.width * 0.6), int(p.height * 0.6)), Image.LANCZOS)
    pp = K.finish(pp, top_y=-1000, cx=-1000)  # shadow only (twine off-canvas)
    K.sheet([pp, tag, sl], ["Colour poster", "Burned on a wood tag", "Burned on a slice"],
            "07_dog_poster_mockups.jpg", "Poster style — colour & wood-burn")
    print("done")
