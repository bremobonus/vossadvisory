"""Dog-face ornaments from a photo: laser files + mock-ups.

Usage: python3 dog.py <fonts_dir> <out_dir>
Reads source/dog_photo.png.
"""
import sys
from pathlib import Path

import numpy as np
import potrace
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
from skimage import exposure
from skimage.filters import threshold_otsu

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import render as R  # noqa: E402
import knight as K  # noqa: E402  (finish / sheet / plywood helpers)

HERE = Path(__file__).parent
LASER = OUT / "laser_files"
LASER.mkdir(parents=True, exist_ok=True)
CROP = (79, 472, 1075, 1800)


# ------------------------------------------------------------------ source
def load():
    g = Image.open(HERE / "source/dog_photo.png").convert("L").crop(CROP)
    a = np.asarray(g, np.float32)
    sm = ndi.gaussian_filter(a, 6)
    m = sm > threshold_otsu(sm)
    m = ndi.binary_opening(m, iterations=4)
    lab, n = ndi.label(m)
    m = lab == (np.argmax(ndi.sum(m, lab, range(1, n + 1))) + 1)
    m = ndi.binary_closing(m, iterations=15)
    m = ndi.binary_fill_holes(m)
    H, W = m.shape
    for y in range(int(H * 0.30), H):  # fill nose/tongue/mouth gaps row by row
        xs = np.where(m[y])[0]
        if len(xs):
            m[y, xs[0]:xs[-1] + 1] = True
    yy, xx = np.mgrid[0:H, 0:W]
    m &= ((xx - W / 2) / (W * 0.49)) ** 2 + ((yy - H * 0.40) / (H * 0.60)) ** 2 <= 1
    m = ndi.binary_closing(m, iterations=28)
    m = ndi.binary_opening(m, iterations=6)
    m = ndi.gaussian_filter(m.astype(float), 4) > 0.5
    eq = exposure.equalize_adapthist(a / 255, clip_limit=0.02)
    return eq.astype(np.float32), m


def to_L(arr):
    return Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8), "L")


# ------------------------------------------------------------------ styles (burn masks, 1 = burn)
def st_photo(g, m):
    gs = np.clip((g - 0.22) / 0.55, 0, 1)  # keep white fur light
    burn = (1 - gs) ** 1.4 * 0.95
    return burn * ndi.gaussian_filter(m.astype(float), 2)


def st_dither(g, m):
    img = to_L(1 - st_photo(g, m)).convert("1")  # Floyd-Steinberg
    return 1 - np.asarray(img, np.float32)


def st_sketch(g, m):
    inv = 1 - g
    blur = ndi.gaussian_filter(inv, 8)
    dodge = np.clip(g / np.maximum(1 - blur, 1e-3), 0, 1)
    burn = (1 - dodge) ** 0.8
    burn = np.clip((burn - 0.08) * 1.6, 0, 1)
    edge = m ^ ndi.binary_erosion(m, iterations=4)
    return np.maximum(burn * m, edge * 0.9)


def st_stencil(g, m):
    s = ndi.gaussian_filter(g, 4)
    out = np.zeros_like(s)
    out[s < 0.28] = 1.0
    out[(s >= 0.28) & (s < 0.40)] = 0.45
    return out * m


def st_minimal(g, m):
    s = ndi.gaussian_filter(g, 3)
    feat = s < 0.22
    feat = ndi.binary_opening(feat, iterations=2)
    edge = m ^ ndi.binary_erosion(m, iterations=5)
    return np.maximum(feat * m, edge * 1.0).astype(np.float32)


# ------------------------------------------------------------------ outputs
def trace_svg(mask, path, scale_mm=70):
    H, W = mask.shape
    bm = potrace.Bitmap(mask[::-1] if False else mask)
    plist = bm.trace(turdsize=50, alphamax=1.0)
    d = []
    for curve in plist:
        s = curve.start_point
        d.append(f"M{s.x:.1f} {s.y:.1f}")
        for seg in curve.segments:
            if seg.is_corner:
                d.append(f"L{seg.c.x:.1f} {seg.c.y:.1f} L{seg.end_point.x:.1f} {seg.end_point.y:.1f}")
            else:
                d.append(f"C{seg.c1.x:.1f} {seg.c1.y:.1f} {seg.c2.x:.1f} {seg.c2.y:.1f} "
                         f"{seg.end_point.x:.1f} {seg.end_point.y:.1f}")
        d.append("Z")
    ys, xs = np.where(mask)
    yt = ys.min(); xt = xs[ys == yt].mean()
    hole = f'<circle cx="{xt:.0f}" cy="{yt + H * 0.07:.0f}" r="{W * 0.018:.1f}"/>'
    hmm = scale_mm * H / W
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{scale_mm}mm" height="{hmm:.1f}mm" '
           f'viewBox="0 0 {W} {H}"><g fill="none" stroke="#ff0000" stroke-width="1">'
           f'<path d="{" ".join(d)}"/>{hole}</g></svg>')
    Path(path).write_text(svg)


def save_engrave_png(burn, path, dpi=300, width_mm=70):
    img = to_L(1 - burn)
    w = int(width_mm / 25.4 * dpi)
    img = img.resize((w, int(w * img.height / img.width)), Image.LANCZOS)
    img.save(path, dpi=(dpi, dpi))


def cutout(burn, m, seed):
    H, W = m.shape
    wood = K.plywood(W, H, seed)
    wood = R.burn(wood, to_L(burn))
    alpha = (m * 255).astype(np.float32)
    inner = ndi.binary_erosion(m, iterations=4)
    edge = (m & ~inner).astype(np.float32)
    arr = np.asarray(wood, np.float32).copy()
    arr[..., :3] *= (1 - 0.6 * edge[..., None])
    arr[..., 3] = alpha
    piece = Image.fromarray(arr.astype(np.uint8), "RGBA")
    piece = piece.resize((int(W * 0.85), int(H * 0.85)), Image.LANCZOS)
    ys, xs = np.where(m)
    yt = ys.min(); xt = int(xs[ys == yt].mean())  # tip of the tallest ear tuft
    top = int((yt + H * 0.07) * 0.85)
    return K.finish(piece, top_y=top, cx=int(xt * 0.85))


def on_slice(burn, m, seed, label=None):
    S = 900
    wood, geo = R.wood_slice(S, seed)
    H, W = m.shape
    ys, xs = np.where(m)
    b = burn[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    tgt_h = int(geo["R"] * (1.30 if label else 1.50))
    img = to_L(b).resize((int(tgt_h * b.shape[1] / b.shape[0]), tgt_h), Image.LANCZOS)
    full = Image.new("L", (S, S), 0)
    top = int(geo["cy"] - geo["R"] * 0.70)
    full.paste(img, ((S - img.width) // 2, top))
    if label:
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(full)
        f = ImageFont.truetype(str(FONTS / "GreatVibes-Regular.ttf"), int(geo["R"] * 0.22))
        R.text_c(d, (S / 2, geo["cy"] + geo["R"] * 0.66), label, f)
    piece = R.burn(wood, full)
    return K.finish(piece, top_y=int(geo["cy"] - geo["R"] * 0.74), cx=S // 2), full


if __name__ == "__main__":
    g, m = load()
    styles = [("photo", "1 · Photo engrave", st_photo),
              ("dither", "2 · Dot dither", st_dither),
              ("sketch", "3 · Pencil sketch", st_sketch)]
    tiles, labels = [], []
    for i, (k, name, fn) in enumerate(styles):
        burn = fn(g, m)
        t, full = on_slice(burn, m, seed=50 + i)
        tiles.append(t)
        labels.append(name + " (slice)")
        save_engrave_png(burn, LASER / f"dog_{k}_engrave.png")
    cut_styles = [("photo", "4 · Photo", st_photo),
                  ("stencil", "5 · Stencil", st_stencil),
                  ("minimal", "6 · Minimal", st_minimal)]
    for i, (k, name, fn) in enumerate(cut_styles):
        burn = fn(g, m)
        tiles.append(cutout(burn, m, seed=60 + i))
        labels.append(name + " (cut-out)")
        save_engrave_png(burn, LASER / f"dog_cutout_{k}_engrave.png")
    trace_svg(m, LASER / "dog_head_cut_outline.svg")
    K.sheet(tiles, labels, "05_dog_face_styles.jpg", "Dog face — slice & cut-out styles")
    print("done")
