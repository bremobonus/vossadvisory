"""Turn a design SVG into a laser-ready SVG: pure black vector paths, no fonts, no white overlays.

Usage: python3 export_svg.py <in.svg> <out.svg> [size_mm]
"""
import io
import sys

import cairosvg
import numpy as np
import potrace
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
mm = float(sys.argv[3]) if len(sys.argv) > 3 else 100
PX = 3200

png = cairosvg.svg2png(url=src, output_width=PX, output_height=PX, background_color="white")
black = np.asarray(Image.open(io.BytesIO(png)).convert("L")) < 128

plist = potrace.Bitmap(~black).trace(turdsize=20, alphamax=1.0, opttolerance=0.3)
d = []
for c in plist:
    s = c.start_point
    d.append(f"M{s.x:.1f} {s.y:.1f}")
    for seg in c.segments:
        if seg.is_corner:
            d.append(f"L{seg.c.x:.1f} {seg.c.y:.1f} L{seg.end_point.x:.1f} {seg.end_point.y:.1f}")
        else:
            d.append(f"C{seg.c1.x:.1f} {seg.c1.y:.1f} {seg.c2.x:.1f} {seg.c2.y:.1f} {seg.end_point.x:.1f} {seg.end_point.y:.1f}")
    d.append("Z")
open(dst, "w").write(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{mm:g}mm" height="{mm:g}mm" viewBox="0 0 {PX} {PX}">'
    f'<path d="{" ".join(d)}" fill="#000" fill-rule="evenodd"/></svg>')
print(dst, len(plist), "shapes")
