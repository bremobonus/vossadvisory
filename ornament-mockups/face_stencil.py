"""Dog face as a high-contrast black & white street-art stencil (no colour).

Usage: python3 face_stencil.py <fonts_dir> <out_dir>
Outputs crisp vector SVGs (traced) + PNG previews + wood-burn mock-ups.
"""
import io
import sys
from pathlib import Path

import cairosvg
import numpy as np
import potrace
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import feature, morphology

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import render as R  # noqa: E402
import knight as K  # noqa: E402
import dog as D  # noqa: E402

LASER = OUT / "laser_files"
VARIANTS = {
    "classic": dict(absT=0.22, locT=0.030, sig=6, edge=3),
    "heavy": dict(absT=0.30, locT=0.020, sig=5, edge=3),
}


def stencil(g0, m, absT, locT, sig, edge):
    """Return bool 'white' mask: True = white (face), False = black."""
    s = ndi.gaussian_filter(g0, 3)
    d = s - ndi.gaussian_filter(s, 35)
    blk = (s < absT) | (d < -locT)
    blk = ndi.gaussian_filter(blk.astype(float), sig) > 0.5
    blk = ndi.binary_opening(blk, iterations=3)
    ed = feature.canny(ndi.gaussian_filter(g0, 1), sigma=6, low_threshold=0.03, high_threshold=0.08)
    blk |= ndi.binary_dilation(ed, iterations=edge)
    white = m & ~blk
    white = morphology.remove_small_objects(white, max_size=600)
    white = ~morphology.remove_small_objects(~white, max_size=500)  # drop black specks
    white &= m
    return white


def trace(mask, alphamax=0.9):
    plist = potrace.Bitmap(~mask).trace(turdsize=80, alphamax=alphamax, opttolerance=0.4)
    d = []
    for c in plist:
        s = c.start_point
        d.append(f"M{s.x:.1f} {s.y:.1f}")
        for seg in c.segments:
            if seg.is_corner:
                d.append(f"L{seg.c.x:.1f} {seg.c.y:.1f} L{seg.end_point.x:.1f} {seg.end_point.y:.1f}")
            else:
                d.append(f"C{seg.c1.x:.1f} {seg.c1.y:.1f} {seg.c2.x:.1f} {seg.c2.y:.1f} "
                         f"{seg.end_point.x:.1f} {seg.end_point.y:.1f}")
        d.append("Z")
    return " ".join(d)


def svg_block(white, pad=60):
    """White face on a solid black block."""
    H, W = white.shape
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{(W + 2 * pad) / 10:.0f}mm" '
            f'height="{(H + 2 * pad) / 10:.0f}mm" viewBox="{-pad} {-pad} {W + 2 * pad} {H + 2 * pad}">'
            f'<rect x="{-pad}" y="{-pad}" width="{W + 2 * pad}" height="{H + 2 * pad}" fill="#000"/>'
            f'<path d="{trace(white)}" fill="#fff" fill-rule="evenodd"/></svg>')


def svg_outline(white, m, pad=60, line=14):
    """No background: black features + thick black outline on white (laser-friendly)."""
    H, W = white.shape
    ring = m & ~ndi.binary_erosion(m, iterations=line)
    black = (m & ~white) | ring
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{(W + 2 * pad) / 10:.0f}mm" '
            f'height="{(H + 2 * pad) / 10:.0f}mm" viewBox="{-pad} {-pad} {W + 2 * pad} {H + 2 * pad}">'
            f'<rect x="{-pad}" y="{-pad}" width="{W + 2 * pad}" height="{H + 2 * pad}" fill="#fff"/>'
            f'<path d="{trace(black)}" fill="#000" fill-rule="evenodd"/></svg>')


def raster(svg_text, w):
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=w)
    return Image.open(io.BytesIO(png)).convert("L")


def burn_from_bw(img_L):
    return 1 - np.asarray(img_L, np.float32) / 255  # black = burn


def slice_reverse(white_img, seed):
    """Slice: dark-burned disc, face left as bare wood."""
    S = 900
    wood, geo = R.wood_slice(S, seed)
    cx, cy, Rr = geo["cx"], geo["cy"], geo["R"] * 0.84
    yy, xx = np.mgrid[0:S, 0:S]
    disc = ((xx - cx) / geo["aspect"]) ** 2 + (yy - cy) ** 2 <= Rr ** 2
    th = int(Rr * 1.72)
    face = white_img.resize((int(th * white_img.width / white_img.height), th), Image.LANCZOS)
    burn = np.where(disc, 1.0, 0.0).astype(np.float32)
    fa = 1 - burn_from_bw(face)  # 1 where white
    ox, oy = int(cx - face.width / 2), int(cy - Rr * 0.86)
    sub = burn[oy:oy + face.height, ox:ox + face.width]
    sub[:] = np.minimum(sub, 1 - fa[:sub.shape[0], :sub.shape[1]])
    burn *= disc
    piece = R.burn(wood, D.to_L(burn))
    return K.finish(piece, top_y=int(geo["cy"] - geo["R"] * 0.74), cx=S // 2), burn


def slice_outline(outline_img, seed):
    S = 900
    wood, geo = R.wood_slice(S, seed)
    th = int(geo["R"] * 1.45)
    im = outline_img.resize((int(th * outline_img.width / outline_img.height), th), Image.LANCZOS)
    full = Image.new("L", (S, S), 0)
    full.paste(Image.fromarray((burn_from_bw(im) * 255).astype(np.uint8)),
               ((S - im.width) // 2, int(geo["cy"] - geo["R"] * 0.68)))
    burn = np.asarray(full, np.float32) / 255
    piece = R.burn(wood, full)
    return K.finish(piece, top_y=int(geo["cy"] - geo["R"] * 0.74), cx=S // 2), burn


def head_cutout(white, m, seed):
    burn = (m & ~white).astype(np.float32)
    return D.cutout(burn, m, seed)


def tile_bw(img_L, h=900):
    im = img_L.convert("RGBA").resize((int(h * img_L.width / img_L.height), h), Image.LANCZOS)
    return K.finish(im, top_y=-2000, cx=-2000)


if __name__ == "__main__":
    g0 = np.asarray(Image.open(D.HERE / "source/dog_photo.png").convert("L").crop(D.CROP), np.float32) / 255
    _, m = D.load()
    whites = {k: stencil(g0, m, **v) for k, v in VARIANTS.items()}
    svgs = {
        "classic": svg_block(whites["classic"]),
        "heavy": svg_block(whites["heavy"]),
        "outline": svg_outline(whites["classic"], m),
    }
    imgs = {}
    for k, sv in svgs.items():
        (LASER / f"dog_face_stencil_{k}.svg").write_text(sv)
        imgs[k] = raster(sv, 1100)
        imgs[k].save(OUT / f"dog_face_stencil_{k}.png")
    # face-only raster (no block) for the reverse slice
    H, W = m.shape
    face_svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
                f'<rect width="{W}" height="{H}" fill="#000"/>'
                f'<path d="{trace(whites["classic"])}" fill="#fff" fill-rule="evenodd"/></svg>')
    face_img = raster(face_svg, 900)
    t4, b4 = slice_reverse(face_img, seed=81)
    t5, b5 = slice_outline(imgs["outline"], seed=82)
    t6 = head_cutout(whites["classic"], m, seed=83)
    D.save_engrave_png(b4, LASER / "dog_face_stencil_slice_reverse_engrave.png", width_mm=80)
    D.save_engrave_png(b5, LASER / "dog_face_stencil_slice_outline_engrave.png", width_mm=80)
    D.save_engrave_png((m & ~whites["classic"]).astype(np.float32),
                       LASER / "dog_face_stencil_cutout_engrave.png")
    tiles = [tile_bw(imgs["classic"]), tile_bw(imgs["heavy"]), tile_bw(imgs["outline"]), t4, t5, t6]
    labels = ["1 · Stencil", "2 · Heavy shadow", "3 · Outline (no block)",
              "4 · Slice, reverse burn", "5 · Slice, outline", "6 · Head cut-out"]
    K.sheet(tiles, labels, "08_dog_face_stencil_bw.jpg", "His face — black & white stencil style")
    print("done")
