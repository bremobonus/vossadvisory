"""Render mock-ups of laser-burned Christmas ornaments on bark-edged wood slices.

Usage: python3 render.py <fonts_dir> <out_dir>
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

SCRIPT = str(FONTS / "GreatVibes-Regular.ttf")
SCRIPT2 = str(FONTS / "Allura.ttf")
ROMAN = str(FONTS / "Cinzel.ttf")
SERIF = str(FONTS / "PlayfairDisplay.ttf")

YEAR = "2026"
COUPLES = [
    ("Amos", "Lauren"),
    ("Jill", "Chris"),
    ("Beth", "Alborz"),
    ("Mark", "Grace"),
    ("Kirsten", "Phill"),
    ("Hofstee", None),
]


# ---------------------------------------------------------------- noise utils
def smooth_noise(h, w, cell, rng):
    small = rng.random((max(2, h // cell + 2), max(2, w // cell + 2))).astype(np.float32)
    img = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def fbm(h, w, rng, cells=(64, 32, 16, 8)):
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for c in cells:
        out += amp * smooth_noise(h, w, c, rng)
        tot += amp
        amp *= 0.55
    return out / tot


# ---------------------------------------------------------------- wood slice
def wood_slice(S, seed):
    """Return RGBA image of a bark-edged slice and geometry info."""
    rng = np.random.default_rng(seed)
    cx, cy = S / 2, S / 2
    R = S * 0.44
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    dx, dy = xx - cx, (yy - cy)
    aspect = 1.0 + rng.uniform(0.04, 0.12)  # slightly oval
    dxa = dx / aspect
    theta = np.arctan2(dy, dxa)
    dist = np.hypot(dxa, dy)

    # irregular outline
    ph = rng.uniform(0, 2 * np.pi, 4)
    edge = R * (1 + 0.025 * np.sin(2 * theta + ph[0]) + 0.018 * np.sin(3 * theta + ph[1])
                + 0.01 * np.sin(7 * theta + ph[2]))
    edge_noise = fbm(S, S, rng, (24, 12, 6)) - 0.5
    edge = edge * (1 + 0.025 * edge_noise)
    rho = dist / edge

    # ---- end grain
    pith = np.array([rng.uniform(-0.08, 0.08), rng.uniform(-0.05, 0.12)]) * R
    pd = np.hypot(dxa - pith[0], dy - pith[1])
    warp = fbm(S, S, rng, (128, 64, 32)) - 0.5
    rings_n = rng.uniform(22, 32)
    rpos = (pd / R) * rings_n + warp * 2.2
    ring = np.mod(rpos, 1.0)
    late = np.clip((ring - 0.72) / 0.28, 0, 1) ** 1.5  # sharp latewood band
    grain = fbm(S, S, rng, (8, 4, 2))
    rays = 0.5 + 0.5 * np.sin(np.arctan2(dy - pith[1], dxa - pith[0]) * rng.uniform(180, 260)
                              + warp * 30)
    base = np.array([236, 219, 188], np.float32)
    dark = np.array([206, 170, 126], np.float32)
    t = np.clip(late * 0.75 + (grain - 0.5) * 0.25 + rays[..., None][..., 0] * 0.05, 0, 1)
    wood = base * (1 - t[..., None]) + dark * t[..., None]
    # heartwood slightly warmer towards centre
    heart = np.clip(1 - pd / (R * 0.55), 0, 1) ** 2
    wood = wood * (1 - 0.06 * heart[..., None]) + np.array([200, 160, 110]) * 0.06 * heart[..., None]
    # pith dot
    wood = np.where((pd < R * 0.018)[..., None], np.array([150, 105, 70], np.float32), wood)

    # ---- cambium / sapwood edge (orange band)
    camb = np.array([196, 120, 62], np.float32)
    cam_t = np.clip((rho - 0.865) / 0.03, 0, 1)
    wood = wood * (1 - cam_t[..., None]) + camb * cam_t[..., None]

    # ---- bark
    bark_n = fbm(S, S, rng, (10, 5, 3, 2))
    bark_streak = 0.5 + 0.5 * np.sin(theta * rng.uniform(70, 110) + bark_n * 9)
    bv = np.clip(0.25 + 0.55 * bark_n + 0.25 * bark_streak, 0, 1)
    bark_light = np.array([140, 128, 112], np.float32)
    bark_dark = np.array([52, 42, 34], np.float32)
    bark = bark_dark * (1 - bv[..., None]) + bark_light * bv[..., None]
    bark *= (1 - 0.35 * np.clip((rho - 0.93) / 0.07, 0, 1))[..., None]  # darker rim
    bark_t = np.clip((rho - 0.895) / 0.012, 0, 1)
    rgb = wood * (1 - bark_t[..., None]) + bark * bark_t[..., None]

    # subtle surface lighting (top-left light) & vignetting of face
    shade = 1 + 0.05 * (-(dxa / R) * 0.5 - (dy / R) * 0.7)
    rgb *= shade[..., None]

    alpha = np.clip((1 - rho) * R / 1.5, 0, 1)
    img = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
    return Image.fromarray(img, "RGBA"), dict(cx=cx, cy=cy, R=R, aspect=aspect)


# ---------------------------------------------------------------- burning
def burn(wood_rgba, mask):
    """Apply a laser-burn look through an L mask (255 = burn) by multiply."""
    m = np.asarray(mask, np.float32) / 255.0
    m_core = np.asarray(mask.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0
    halo = np.asarray(mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)),
                      np.float32) / 255.0
    arr = np.asarray(wood_rgba, np.float32)
    rgb = arr[..., :3]
    burn_col = np.array([58, 32, 18], np.float32) / 255.0
    halo_col = np.array([170, 110, 60], np.float32) / 255.0
    rgb = rgb * (1 - 0.35 * halo[..., None] * (1 - halo_col))
    rgb = rgb * (1 - 0.92 * m_core[..., None] * (1 - burn_col))
    # tiny char variation
    rng = np.random.default_rng(1)
    rgb *= (1 - 0.12 * m[..., None] * rng.random(m.shape)[..., None])
    arr[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def fit_font(path, text, max_w, start, draw, min_size=10, var=None):
    size = start
    while size > min_size:
        f = ImageFont.truetype(path, size)
        if var is not None:
            try:
                f.set_variation_by_axes([var])
            except Exception:
                pass
        b = draw.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= max_w:
            return f
        size -= 4
    return ImageFont.truetype(path, min_size)


def text_c(draw, xy, text, font, fill=255):
    b = draw.textbbox((0, 0), text, font=font)
    w, h = b[2] - b[0], b[3] - b[1]
    draw.text((xy[0] - w / 2 - b[0], xy[1] - h / 2 - b[1]), text, font=font, fill=fill)
    return h


def star(draw, cx, cy, r, fill=255, w=3):
    for k in range(4):
        a = k * math.pi / 4
        draw.line([(cx - r * math.cos(a), cy - r * math.sin(a)),
                   (cx + r * math.cos(a), cy + r * math.sin(a))], fill=fill, width=w if k % 2 == 0 else max(1, w - 1))


def snowflake(draw, cx, cy, r, fill=255, w=3):
    for k in range(6):
        a = k * math.pi / 3
        x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a)
        draw.line([(cx, cy), (x2, y2)], fill=fill, width=w)
        for s in (0.55, 0.8):
            px, py = cx + r * s * math.cos(a), cy + r * s * math.sin(a)
            for d in (-1, 1):
                b = a + d * math.pi / 4
                L = r * 0.22 * (1.2 - s)
                draw.line([(px, py), (px + L * 2 * math.cos(b), py + L * 2 * math.sin(b))], fill=fill, width=max(2, w - 1))


def pine_sprig(draw, x0, y0, x1, y1, fill=255, w=3, needles=16, flip=False):
    draw.line([(x0, y0), (x1, y1)], fill=fill, width=w)
    ang = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    for i in range(1, needles):
        t = i / needles
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        nl = L * 0.16 * (1 - abs(t - 0.45))
        for d in (-1, 1):
            a = ang + d * 0.75
            draw.line([(px, py), (px + nl * math.cos(a), py + nl * math.sin(a))], fill=fill, width=max(2, w - 1))


def holly(draw, cx, cy, s, fill=255):
    for d in (-1, 1):
        pts = []
        for k in range(9):
            t = k / 8
            x = cx + d * s * (0.15 + 1.1 * t)
            y = cy - s * 0.35 * math.sin(math.pi * t) - s * 0.1 * t
            pts.append((x, y))
        lower = []
        for k in range(8, -1, -1):
            t = k / 8
            x = cx + d * s * (0.15 + 1.1 * t)
            y = cy + s * 0.3 * math.sin(math.pi * t) - s * 0.1 * t + (s * 0.06 if k % 2 else 0)
            lower.append((x, y))
        draw.polygon(pts + lower, outline=fill, width=3)
        draw.line([(cx + d * s * 0.15, cy - s * 0.05), (cx + d * s * 1.2, cy - s * 0.12)], fill=fill, width=2)
    for (ox, oy) in ((0, -0.18), (-0.18, 0.1), (0.18, 0.1)):
        r = s * 0.16
        draw.ellipse([cx + ox * s - r, cy + oy * s - r, cx + ox * s + r, cy + oy * s + r], fill=fill)


# ---------------------------------------------------------------- designs
def design_mask(S, geo, names, style):
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    cx, cy, R = geo["cx"], geo["cy"], geo["R"]
    face = R * 0.80
    a, b = names

    if style == "script":
        if b is None:
            f = fit_font(SCRIPT, a, face * 1.55, int(R * 0.55), d)
            text_c(d, (cx, cy - R * 0.02), a, f)
            fy = ImageFont.truetype(SERIF, int(R * 0.11))
            text_c(d, (cx, cy + R * 0.40), f"~ {YEAR} ~", fy)
            snowflake(d, cx, cy - R * 0.45, R * 0.10, w=4)
        else:
            f = fit_font(SCRIPT, max(a, b, key=len), face * 1.35, int(R * 0.36), d)
            text_c(d, (cx, cy - R * 0.26), a, f)
            amp = ImageFont.truetype(SCRIPT, int(R * 0.26))
            text_c(d, (cx, cy + R * 0.0), "&", amp)
            text_c(d, (cx, cy + R * 0.28), b, f)
            fy = ImageFont.truetype(SERIF, int(R * 0.09))
            text_c(d, (cx, cy + R * 0.58), YEAR, fy)
            star(d, cx - R * 0.22, cy + R * 0.58, R * 0.035, w=3)
            star(d, cx + R * 0.22, cy + R * 0.58, R * 0.035, w=3)

    elif style == "classic":
        label = a.upper() if b is None else f"{a.upper()} & {b.upper()}"
        top = ImageFont.truetype(SCRIPT2, int(R * 0.17))
        text_c(d, (cx, cy - R * 0.40), "Merry Christmas", top)
        if b is None:
            f = fit_font(ROMAN, label, face * 1.45, int(R * 0.30), d)
            text_c(d, (cx, cy + R * 0.02), label, f)
        else:
            f = fit_font(ROMAN, a.upper(), face * 1.25, int(R * 0.21), d)
            text_c(d, (cx, cy - R * 0.11), a.upper(), f)
            fa = ImageFont.truetype(SCRIPT2, int(R * 0.18))
            text_c(d, (cx, cy + R * 0.06), "&", fa)
            text_c(d, (cx, cy + R * 0.23), b.upper(), f)
        d.line([(cx - R * 0.42, cy + R * 0.44), (cx - R * 0.08, cy + R * 0.44)], fill=255, width=3)
        d.line([(cx + R * 0.08, cy + R * 0.44), (cx + R * 0.42, cy + R * 0.44)], fill=255, width=3)
        fy = ImageFont.truetype(ROMAN, int(R * 0.08))
        text_c(d, (cx, cy + R * 0.44), YEAR, fy)

    elif style == "sprig":
        pine_sprig(d, cx - R * 0.55, cy - R * 0.36, cx - R * 0.02, cy - R * 0.50, w=4)
        pine_sprig(d, cx + R * 0.55, cy - R * 0.36, cx + R * 0.02, cy - R * 0.50, w=4)
        r = R * 0.028
        for ox, oy in ((-0.045, -0.50), (0.045, -0.50), (0.0, -0.43)):
            d.ellipse([cx + ox * R - r, cy + oy * R - r, cx + ox * R + r, cy + oy * R + r], outline=255, width=4)
        if b is None:
            f = fit_font(SCRIPT, a, face * 1.5, int(R * 0.46), d)
            text_c(d, (cx, cy + R * 0.05), a, f)
        else:
            f = fit_font(SCRIPT, f"{a} & {b}", face * 1.55, int(R * 0.30), d)
            text_c(d, (cx, cy + R * 0.02), f"{a} & {b}", f)
        fy = ImageFont.truetype(SERIF, int(R * 0.10))
        text_c(d, (cx, cy + R * 0.40), f"Christmas {YEAR}", fy)
    return m


# ---------------------------------------------------------------- assembly
def twine(canvas, geo, offset):
    """Draw a hanging twine loop through a hole at the top."""
    ox, oy = offset
    cx, cy, R = geo["cx"] + ox, geo["cy"] + oy, geo["R"]
    hx, hy = cx, cy - R * 0.74
    d = ImageDraw.Draw(canvas)
    hr = R * 0.035
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(70, 45, 28, 255))
    pts = []
    for k in range(41):
        t = k / 40
        a = math.pi * t
        x = hx + R * 0.16 * math.sin(2 * a) * 0.9
        y = hy - R * 0.62 * math.sin(a) ** 0.8
        pts.append((x, y))
    for w, col in ((10, (150, 120, 80, 255)), (6, (200, 170, 120, 255))):
        d.line(pts, fill=col, width=w, joint="curve")
    for i in range(0, len(pts) - 1, 2):
        d.line([pts[i], pts[i + 1]], fill=(120, 92, 60, 255), width=3)


def render_ornament(names, style, seed, S=900):
    wood, geo = wood_slice(S, seed)
    mask = design_mask(S, geo, names, style)
    burned = burn(wood, mask)
    pad = 260
    canvas = Image.new("RGBA", (S, S + pad), (0, 0, 0, 0))
    # shadow
    sh = Image.new("L", (S, S + pad), 0)
    a = burned.split()[3]
    sh.paste(a, (14, pad + 22))
    sh = sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.45))
    shadow = Image.new("RGBA", (S, S + pad), (40, 25, 10, 255))
    shadow.putalpha(sh)
    canvas = Image.alpha_composite(canvas, shadow)
    canvas.alpha_composite(burned, (0, pad))
    twine(canvas, geo, (0, pad))
    return canvas


def pine_table(w, h, seed=3):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = fbm(h, w, rng, (256, 128, 64))
    lines = 0.5 + 0.5 * np.sin(yy / h * 140 + n * 3 + xx / w * 1.5)
    lines = lines ** 10
    fine = fbm(h, w, rng, (4, 2))
    base = np.array([228, 204, 165], np.float32)
    dark = np.array([196, 160, 112], np.float32)
    t = np.clip(lines * 0.7 + (fine - 0.5) * 0.25, 0, 1)
    rgb = base * (1 - t[..., None]) + dark * t[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")


def label(img, text, xy, size=40):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(SERIF, size)
    b = d.textbbox((0, 0), text, font=f)
    d.text((xy[0] - (b[2] - b[0]) / 2, xy[1]), text, font=f, fill=(70, 45, 25, 255))


def sheet(style, fname, title):
    tiles = [render_ornament(n, style, seed=10 + i) for i, n in enumerate(COUPLES)]
    tw, th = tiles[0].size
    scale = 0.62
    tiles = [t.resize((int(tw * scale), int(th * scale)), Image.LANCZOS) for t in tiles]
    tw, th = tiles[0].size
    cols, rows, gap = 3, 2, 40
    W = cols * tw + (cols + 1) * gap
    H = rows * (th + 70) + gap * 2 + 110
    bg = pine_table(W, H)
    label(bg, title, (W / 2, 30), 52)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        x = gap + c * (tw + gap)
        y = 110 + gap + r * (th + 70)
        bg.alpha_composite(t, (x, y))
        a, b = COUPLES[i]
        label(bg, a if b is None else f"{a} & {b}", (x + tw / 2, y + th + 5), 34)
    bg.convert("RGB").save(OUT / fname, quality=92)
    return OUT / fname


def compare():
    styles = [("script", "A · Script"), ("classic", "B · Classic"), ("sprig", "C · Pine sprig")]
    tiles = [render_ornament(("Amos", "Lauren"), s, seed=21) for s, _ in styles]
    tiles += [render_ornament(("Hofstee", None), s, seed=15) for s, _ in styles]
    tw, th = tiles[0].size
    scale = 0.62
    tiles = [t.resize((int(tw * scale), int(th * scale)), Image.LANCZOS) for t in tiles]
    tw, th = tiles[0].size
    gap = 40
    W = 3 * tw + 4 * gap
    H = 2 * (th + 70) + 110 + 2 * gap
    bg = pine_table(W, H, seed=8)
    label(bg, "Design options", (W / 2, 30), 52)
    for i, t in enumerate(tiles):
        r, c = divmod(i, 3)
        x = gap + c * (tw + gap)
        y = 110 + gap + r * (th + 70)
        bg.alpha_composite(t, (x, y))
        label(bg, styles[c][1], (x + tw / 2, y + th + 5), 34)
    bg.convert("RGB").save(OUT / "00_design_options.jpg", quality=92)


if __name__ == "__main__":
    compare()
    sheet("script", "01_all_script.jpg", "Style A · Script — full set")
    sheet("classic", "02_all_classic.jpg", "Style B · Classic — full set")
    sheet("sprig", "03_all_pine_sprig.jpg", "Style C · Pine sprig — full set")
    for i, n in enumerate(COUPLES):
        nm = n[0] if n[1] is None else f"{n[0]}_{n[1]}"
        render_ornament(n, "script", seed=10 + i).save(OUT / f"single_script_{nm}.png")
    print("done")
