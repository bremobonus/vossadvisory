"""Knight-helmet cut-out ornament designs: laser SVGs + rendered mock-ups.

Usage: python3 knight.py <fonts_dir> <out_dir>
SVGs are 80 x 104 mm (about 3.1 x 4.1 in).  Colour key in every file:
  red   (#ff0000) hairline = CUT through
  black              = ENGRAVE / burn
"""
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
import cairosvg

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.argv = [sys.argv[0], str(FONTS), str(OUT)]
import render as R  # noqa: E402  (re-use wood + burn helpers)

LASER = OUT / "laser_files"
LASER.mkdir(parents=True, exist_ok=True)
CUT = "#ff0000"

# ------------------------------------------------------------------ geometry
HELMET = ("M200 18 C285 22 345 90 348 185 L350 300 C350 360 320 405 272 430 "
          "L272 452 L322 468 C346 478 356 496 356 512 L44 512 C44 496 54 478 78 468 "
          "L128 452 L128 430 C80 405 50 360 50 300 L52 185 C55 90 115 22 200 18 Z")
COMB = "M178 30 C186 2 214 2 222 30"
VISOR = "M66 168 Q200 140 334 168 L338 262 Q200 290 62 262 Z"
LOWER = "M86 270 Q200 296 314 270 L304 366 Q200 398 96 366 Z"
GORGET_LINES = ["M92 478 Q200 466 308 478", "M66 496 Q200 482 334 496"]
NOSE = "M188 262 L200 300 L212 262"


def slits(n=9, x0=104, x1=296):
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        bow = ((x - 200) / 100) ** 2 * 8
        y0, y1 = 182 + bow, 248 + bow * 0.4
        w = 9
        out.append(f'<rect x="{x - w / 2:.1f}" y="{y0:.1f}" width="{w}" height="{y1 - y0:.1f}" rx="4.5"/>')
    return "".join(out)


def lattice(step=16, holes=False):
    if holes:  # diamond holes for pierced version
        s = []
        for j, y in enumerate(range(282, 372, 16)):
            for x in range(100 + (8 if j % 2 else 0), 304, 16):
                s.append(f'<path d="M{x} {y - 5} L{x + 5} {y} L{x} {y + 5} L{x - 5} {y} Z"/>')
        return "".join(s)
    s = []
    for k in range(-20, 30):
        x = 40 + k * step
        s.append(f'<line x1="{x}" y1="260" x2="{x + 140}" y2="400"/>')
        s.append(f'<line x1="{x + 140}" y1="260" x2="{x}" y2="400"/>')
    return "".join(s)


def rivets(r=4.5):
    pts = []
    for t in np.linspace(0.06, 0.94, 11):  # along visor top curve
        x = 66 + 268 * t
        y = (1 - t) ** 2 * 168 + 2 * (1 - t) * t * 140 + t ** 2 * 168 - 12
        pts.append((x, y))
    for y in (200, 240, 290, 330):
        pts += [(58 + (y - 200) * 0.05, y), (342 - (y - 200) * 0.05, y)]
    for x in range(100, 310, 26):
        pts.append((x, 489 - abs(x - 200) * 0.02))
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>' for x, y in pts)


SWIRL_R = ("M232 60 C270 62 300 100 282 128 C270 146 246 132 258 116 C264 108 276 114 272 122 "
           "M300 300 C318 330 300 360 276 350 C262 344 268 324 282 330 "
           "M220 432 C250 440 262 452 250 462")


def mirror(d):
    # mirror an SVG path's x coordinates about x=200 (absolute commands only)
    import re
    toks = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d)
    out, nums = [], []
    for t in toks:
        if t[0].isalpha():
            out.append(t)
        else:
            out.append(t)
    res, is_x = [], True
    for t in out:
        if t[0].isalpha():
            res.append(t)
            is_x = True
        else:
            v = float(t)
            res.append(f"{400 - v:g}" if is_x else t)
            is_x = not is_x
    return " ".join(res)


SWIRLS = SWIRL_R + " " + mirror(SWIRL_R)


# ------------------------------------------------------------------ styles
def svg(body, extra_defs="", label=None):
    lab = ""
    if label:
        lab = (f'<text x="200" y="420" text-anchor="middle" font-family="Great Vibes" '
               f'font-size="44" fill="#000">{label}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="104mm" viewBox="0 0 400 520">'
            f'<defs><clipPath id="lc"><path d="{LOWER}"/></clipPath>{extra_defs}</defs>{body}{lab}</svg>')


def style_lineart():
    """Cut the helmet outline, engrave every detail as line work."""
    eng = (f'<g fill="none" stroke="#000" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">'
           f'<path d="M200 62 L200 160"/><path d="{VISOR}"/><path d="{LOWER}"/>'
           f'<path d="{NOSE}"/>' + "".join(f'<path d="{g}"/>' for g in GORGET_LINES) +
           f'<path d="{SWIRLS}" stroke-width="3"/></g>'
           f'<g fill="#000">{slits()}{rivets()}</g>'
           f'<g clip-path="url(#lc)" stroke="#000" stroke-width="2">{lattice()}</g>')
    cut = f'<path d="{HELMET}" fill="none" stroke="{CUT}" stroke-width="0.5"/>'
    return eng, cut, None


def style_pierced():
    """Visor slits and diamond grille cut right through: light shows through."""
    eng = (f'<g fill="none" stroke="#000" stroke-width="3.5" stroke-linecap="round">'
           f'<path d="M200 62 L200 160"/><path d="{VISOR}"/><path d="{NOSE}"/>'
           + "".join(f'<path d="{g}"/>' for g in GORGET_LINES) + '</g>'
           f'<g fill="#000">{rivets(4)}</g>')
    holes = f'<g fill="#fff">{slits()}{lattice(holes=True)}</g>'
    cut = (f'<path d="{HELMET}" fill="none" stroke="{CUT}" stroke-width="0.5"/>'
           f'<g fill="none" stroke="{CUT}" stroke-width="0.5">{slits()}{lattice(holes=True)}</g>')
    return eng, cut, holes


def style_reverse():
    """Whole face burned dark; details left as bare wood (reverse engrave)."""
    eng = (f'<path d="{HELMET}" fill="#000"/>'
           f'<g fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
           f'<path d="M200 62 L200 160"/><path d="{VISOR}"/><path d="{LOWER}"/>'
           f'<path d="{NOSE}"/>' + "".join(f'<path d="{g}"/>' for g in GORGET_LINES) +
           f'<path d="{SWIRLS}" stroke-width="3.5"/></g>'
           f'<g fill="#fff">{slits()}{rivets()}</g>'
           f'<g clip-path="url(#lc)" stroke="#fff" stroke-width="2.5">{lattice()}</g>')
    cut = f'<path d="{HELMET}" fill="none" stroke="{CUT}" stroke-width="0.5"/>'
    return eng, cut, None


def style_bold():
    """Chunky woodcut / stencil: thick shapes, simple, burns fast and clean."""
    eng = (f'<path d="{VISOR}" fill="#000"/><path d="{LOWER}" fill="#000"/>'
           f'<g fill="#fff">{slits(7, 112, 288)}</g>'
           f'<g clip-path="url(#lc)" stroke="#fff" stroke-width="5">{lattice(26)}</g>'
           f'<g fill="none" stroke="#000" stroke-width="10" stroke-linecap="round" stroke-linejoin="round">'
           f'<path d="M200 62 L200 150"/>'
           + "".join(f'<path d="{g}"/>' for g in GORGET_LINES) + '</g>'
           f'<path d="{HELMET}" fill="none" stroke="#000" stroke-width="12"/>')
    cut = f'<path d="{HELMET}" fill="none" stroke="{CUT}" stroke-width="0.5"/>'
    return eng, cut, None


STYLES = [("lineart", "1 · Line-art engrave", style_lineart),
          ("pierced", "2 · Pierced visor", style_pierced),
          ("reverse", "3 · Reverse burn", style_reverse),
          ("bold", "4 · Bold woodcut", style_bold)]


# ------------------------------------------------------------------ raster
def rasterize(page, svg_text, w=800):
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=w, output_height=int(w * 1.3))
    return Image.open(io.BytesIO(png)).convert("RGBA")


def mask_from(img, invert_white=False):
    a = np.asarray(img, np.float32)
    alpha = a[..., 3] / 255
    lum = a[..., :3].mean(-1) / 255
    m = alpha * (lum if invert_white else (1 - lum))
    return Image.fromarray((m * 255).astype(np.uint8), "L")


def plywood(w, h, seed):
    t = R.pine_table(w, h, seed=seed)
    arr = np.asarray(t, np.float32)
    arr[..., :3] = arr[..., :3] * 0.6 + np.array([245, 225, 190]) * 0.4
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def cutout_mockup(page, style_fn, seed, label=None):
    eng, cut, holes = style_fn()
    shape = mask_from(rasterize(page, svg(f'<path d="{HELMET}" fill="#000"/>')))
    W, H = shape.size
    wood = plywood(W, H, seed)
    burn_m = mask_from(rasterize(page, svg(eng, label=label)))
    burn_m = Image.fromarray(np.minimum(np.asarray(burn_m), np.asarray(shape)))
    wood = R.burn(wood, burn_m)
    alpha = np.asarray(shape, np.float32)
    if holes:
        hm = mask_from(rasterize(page, svg(holes)), invert_white=True)
        alpha = alpha * (1 - np.asarray(hm, np.float32) / 255)
    # charred laser-cut edge
    a_img = Image.fromarray(alpha.astype(np.uint8))
    inner = np.asarray(a_img.filter(ImageFilter.MinFilter(7)), np.float32)
    edge = np.clip((alpha - inner) / 255, 0, 1)
    arr = np.asarray(wood, np.float32)
    arr[..., :3] *= (1 - 0.65 * edge[..., None])
    arr[..., 3] = alpha
    piece = Image.fromarray(arr.astype(np.uint8), "RGBA")
    return finish(piece, top_y=int(H * 0.075), cx=W // 2)


def slice_mockup(page, seed, label="Hofstee"):
    S = 900
    wood, geo = R.wood_slice(S, seed)
    eng, _, _ = style_lineart()
    inner = (f'<g transform="translate(200 235) scale(0.66) translate(-200 -280)">{eng}'
             f'<path d="{HELMET}" fill="none" stroke="#000" stroke-width="5"/></g>')
    lab = (f'<text x="200" y="445" text-anchor="middle" font-family="Great Vibes" '
           f'font-size="50" fill="#000">{label}</text>') if label else ""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 520"><defs><clipPath id="lc">'
         f'<path d="{LOWER}"/></clipPath></defs>{inner}{lab}</svg>')
    m = mask_from(rasterize(page, s, w=int(S * 0.62)))
    full = Image.new("L", (S, S), 0)
    full.paste(m, ((S - m.width) // 2, int(S * 0.13)))
    piece = R.burn(wood, full)
    open(LASER / f"knight_on_slice_{label or 'plain'}.svg", "w").write(s.replace(
        'viewBox', 'width="80mm" height="104mm" viewBox'))
    return finish(piece, top_y=int(geo["cy"] - geo["R"] * 0.74), cx=S // 2, hole=True)


def finish(piece, top_y, cx, hole=True):
    """Add shadow + twine loop above the piece."""
    W, H = piece.size
    pad = 240
    canvas = Image.new("RGBA", (W + 40, H + pad + 40), (0, 0, 0, 0))
    sh = Image.new("L", canvas.size, 0)
    sh.paste(piece.split()[3], (20 + 14, pad + 22))
    sh = sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.45))
    shadow = Image.new("RGBA", canvas.size, (40, 25, 10, 255))
    shadow.putalpha(sh)
    canvas = Image.alpha_composite(canvas, shadow)
    canvas.alpha_composite(piece, (20, pad))
    R.twine(canvas, dict(cx=cx + 20, cy=pad + top_y + 0.74 * 300, R=300), (0, 0))
    return canvas


def sheet(tiles, labels, fname, title):
    sc = 0.55
    tiles = [t.resize((int(t.width * sc), int(t.height * sc)), Image.LANCZOS) for t in tiles]
    tw = max(t.width for t in tiles)
    th = max(t.height for t in tiles)
    cols = 3 if len(tiles) > 4 else len(tiles)
    rows = math.ceil(len(tiles) / cols)
    gap = 40
    W = cols * tw + (cols + 1) * gap
    Hh = rows * (th + 70) + 110 + gap
    bg = R.pine_table(W, Hh, seed=5)
    R.label(bg, title, (W / 2, 30), 52)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        x = gap + c * (tw + gap) + (tw - t.width) // 2
        y = 110 + r * (th + 70) + (th - t.height)
        bg.alpha_composite(t, (x, y))
        R.label(bg, labels[i], (x + t.width / 2, y + t.height + 5), 34)
    bg.convert("RGB").save(OUT / fname, quality=92)


if __name__ == "__main__":
    if True:
        page = None
        tiles, labels = [], []
        for i, (key, name, fn) in enumerate(STYLES):
            tiles.append(cutout_mockup(page, fn, seed=30 + i))
            labels.append(name)
            eng, cut, _ = fn()
            open(LASER / f"knight_{key}.svg", "w").write(svg(eng + cut))
        tiles.append(cutout_mockup(page, style_lineart, seed=40, label=None))
        tiles[-1] = None
        tiles.pop()
        tiles.append(slice_mockup(page, seed=17, label="Hofstee"))
        labels.append("5 · Burned on a slice")
        tiles.append(slice_mockup(page, seed=19, label=None))
        labels.append("6 · Slice, helmet only")
        sheet(tiles, labels, "04_knight_helmet_styles.jpg", "Knight helmet — cut-out & burn styles")
        for t, l in zip(tiles, labels):
            t.save(OUT / f"knight_{l.split('· ')[1].replace(' ', '_').lower()}.png")
    print("done")
