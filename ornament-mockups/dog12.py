"""12 different ways to re-render the dog's face from the original photo (all laser-engravable).

Usage: python3 dog12.py <fonts_dir> <out_dir>
Each style -> out/dog12/NN_name.png (black = burn, white = bare wood) + a contact sheet.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from skimage import feature

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import dog as D  # noqa: E402
import face_stencil as FS  # noqa: E402

DST = OUT / "dog12"
DST.mkdir(parents=True, exist_ok=True)
SCALE = 0.6


def prep():
    g_eq, m = D.load()
    g0 = np.asarray(Image.open(D.HERE / "source/dog_photo.png").convert("L").crop(D.CROP), np.float32) / 255
    H, W = m.shape
    size = (int(W * SCALE), int(H * SCALE))
    rs = lambda a: np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize(size, Image.LANCZOS), np.float32) / 255
    g_eq, g0, mf = rs(g_eq), rs(g0), rs(m.astype(np.float32))
    m = mf > 0.5
    gs = np.clip((g_eq - 0.22) / 0.55, 0, 1)          # fur pushed to white
    dark = (1 - gs) ** 1.2 * m                         # 0 = no burn, 1 = full burn
    return g_eq, g0, m, dark


def outline(m, w=2):
    return m & ~ndi.binary_erosion(m, iterations=w)


def finish(black, m, line=2):
    """black: bool or float burn map -> white image with black marks, plus a thin outline."""
    b = black.astype(np.float32)
    if line:
        b = np.maximum(b, outline(m, line))
    return 1 - np.clip(b, 0, 1)


# ------------------------------------------------------------------ the 12 styles
def s_photo(g_eq, g0, m, dark):
    return 1 - dark * 0.95


def s_halftone(g_eq, g0, m, dark, cell=11):
    H, W = m.shape
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)
    for y in range(cell // 2, H, cell):
        for x in range(cell // 2, W, cell):
            v = dark[y, x]
            if v > 0.04:
                r = np.sqrt(v) * cell * 0.62
                d.ellipse([x - r, y - r, x + r, y + r], fill=0)
    return np.minimum(np.asarray(img, np.float32) / 255, finish(np.zeros_like(m), m))


def s_engrave_lines(g_eq, g0, m, dark, period=7):
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wave = 2.5 * np.sin(xx / 40) + 6 * ndi.gaussian_filter(dark, 12)
    ph = np.mod((yy + wave) / period, 1.0)
    width = np.clip(dark * 0.9, 0, 0.9)
    black = (np.abs(ph - 0.5) < width / 2) & m
    return finish(black, m)


def s_crosshatch(g_eq, g0, m, dark, p=8):
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W]
    lines = [((xx + yy) % p) < 1.6, ((xx - yy) % p) < 1.6, (yy % p) < 1.4, (xx % p) < 1.4]
    black = np.zeros_like(m)
    for lvl, ln in zip((0.18, 0.38, 0.58, 0.78), lines):
        black |= (dark > lvl) & ln
    return finish(black & m, m)


def s_pencil(g_eq, g0, m, dark):
    inv = 1 - g_eq
    blur = ndi.gaussian_filter(inv, 10)
    dodge = np.clip(g_eq / np.maximum(1 - blur, 1e-3), 0, 1)
    shade = np.clip((1 - dodge) * 1.5, 0, 1) ** 0.9
    return 1 - np.clip(shade * m, 0, 1) * 0.92


def s_ink(g_eq, g0, m, dark):
    s1 = ndi.gaussian_filter(g0, 1.4)
    s2 = ndi.gaussian_filter(g0, 1.4 * 1.6)
    dog = s1 - 0.98 * s2
    lines = dog < -0.012
    lines = ndi.binary_opening(lines, iterations=1)
    fills = ndi.gaussian_filter(dark, 2) > 0.72
    return finish((lines | fills) & m, m, 3)


def s_stipple(g_eq, g0, m, dark, seed=4):
    rng = np.random.default_rng(seed)
    H, W = m.shape
    p = ndi.gaussian_filter(dark, 1.5) ** 1.6 * 0.12
    pts = np.argwhere(rng.random((H, W)) < p)
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)
    for y, x in pts:
        d.ellipse([x - 1.3, y - 1.3, x + 1.3, y + 1.3], fill=0)
    return np.minimum(np.asarray(img, np.float32) / 255, finish(np.zeros_like(m), m))


def s_woodcut(g_eq, g0, m, dark, period=10):
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sd = ndi.gaussian_filter(dark, 6)
    ph = np.mod((yy + 40 * ndi.gaussian_filter(g_eq, 18) + 3 * np.sin(xx / 25)) / period, 1.0)
    width = np.clip(sd * 1.15, 0.0, 1.0)
    black = (np.abs(ph - 0.5) < width / 2) | (sd > 0.8)
    return finish(black & m, m, 4)


def s_stencil(g_eq, g0, m, dark):
    H0, W0 = m.shape
    g_full = np.asarray(Image.open(D.HERE / "source/dog_photo.png").convert("L").crop(D.CROP), np.float32) / 255
    _, m_full = D.load()
    white = FS.stencil(g_full, m_full, **FS.VARIANTS["classic"])
    blk = np.asarray(Image.fromarray(((m_full & ~white) * 255).astype(np.uint8)).resize((W0, H0), Image.LANCZOS)) > 127
    return finish(blk & m, m, 4)


def s_posterize(g_eq, g0, m, dark):
    s = ndi.median_filter(ndi.gaussian_filter(dark, 3), size=7)
    out = np.ones_like(s)
    out[s > 0.30] = 0.55
    out[s > 0.62] = 0.0
    out[~m] = 1
    return np.minimum(out, finish(np.zeros_like(m), m, 3))


def s_contours(g_eq, g0, m, dark, n=11):
    s = ndi.gaussian_filter(g_eq, 3.5)
    q = np.floor(s * n)
    edge = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1))
    edge = ndi.binary_dilation(edge, iterations=1)
    feat = ndi.gaussian_filter(dark, 2) > 0.85
    return finish((edge | feat) & m, m, 3)


def s_minimal(g_eq, g0, m, dark):
    s = ndi.gaussian_filter(g0, 3)
    feat = ndi.binary_opening(s < 0.22, iterations=2)
    ed = feature.canny(ndi.gaussian_filter(g0, 1), sigma=5, low_threshold=0.05, high_threshold=0.12)
    ed = ndi.binary_dilation(ed, iterations=1)
    lab, n = ndi.label(ed)
    if n:
        sizes = ndi.sum(ed, lab, range(1, n + 1))
        ed = np.isin(lab, np.where(sizes > 120)[0] + 1)
    return finish((feat | ed) & m, m, 4)


STYLES = [
    ("Photo engrave", s_photo), ("Halftone dots", s_halftone), ("Engraved lines", s_engrave_lines),
    ("Crosshatch", s_crosshatch), ("Pencil sketch", s_pencil), ("Ink drawing", s_ink),
    ("Stipple", s_stipple), ("Woodcut", s_woodcut), ("Bold stencil", s_stencil),
    ("3-tone poster", s_posterize), ("Contour lines", s_contours), ("Minimal line art", s_minimal),
]


def contact_sheet(images, labels, path, cols=4, tile_h=520):
    f = ImageFont.truetype(str(FONTS / "PlayfairDisplay.ttf"), 30)
    ft = ImageFont.truetype(str(FONTS / "PlayfairDisplay.ttf"), 46)
    tiles = []
    for im in images:
        pil = Image.fromarray((im * 255).astype(np.uint8))
        tiles.append(pil.resize((int(tile_h * pil.width / pil.height), tile_h), Image.LANCZOS))
    tw = max(t.width for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    gap, lab = 30, 50
    Wd = cols * tw + (cols + 1) * gap
    Hd = rows * (tile_h + lab + gap) + gap + 80
    sheet = Image.new("RGB", (Wd, Hd), (250, 247, 240))
    d = ImageDraw.Draw(sheet)
    title = "His face — 12 styles (black = burn)"
    tb = d.textbbox((0, 0), title, font=ft)
    d.text(((Wd - tb[2]) / 2, 20), title, font=ft, fill=(60, 40, 25))
    for i, (t, l) in enumerate(zip(tiles, labels)):
        r, c = divmod(i, cols)
        x = gap + c * (tw + gap) + (tw - t.width) // 2
        y = 90 + r * (tile_h + lab + gap)
        sheet.paste(t, (x, y))
        lb = d.textbbox((0, 0), l, font=f)
        d.text((gap + c * (tw + gap) + (tw - lb[2]) / 2, y + tile_h + 8), l, font=f, fill=(60, 40, 25))
    sheet.save(path, quality=92)


if __name__ == "__main__":
    g_eq, g0, m, dark = prep()
    imgs, labs = [], []
    for i, (name, fn) in enumerate(STYLES):
        im = np.clip(fn(g_eq, g0, m, dark), 0, 1)
        Image.fromarray((im * 255).astype(np.uint8)).save(DST / f"{i + 1:02d}_{name.lower().replace(' ', '_').replace('-', '')}.png")
        imgs.append(im)
        labs.append(f"{i + 1} · {name}")
    contact_sheet(imgs, labs, OUT / "20_dog_face_12_styles.jpg")
    print("done")
