"""Kirstin & Phil: alternative middle symbols (house with heart, family of four, tent).

Usage: python3 kp_options.py <fonts_dir> <out_dir>
"""
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import symbols as S  # noqa: E402
import knight as K  # noqa: E402
import ref_set as R  # noqa: E402

B, W = S.B, S.W
L = lambda x1, y1, x2, y2, w: (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{B}" '
                               f'stroke-width="{w}" stroke-linecap="round"/>')
HEART = "M0 14 C-20 0 -18 -16 -8 -16 C-3 -16 0 -12 0 -9 C0 -12 3 -16 8 -16 C18 -16 20 0 0 14 Z"


def house_heart():
    g = (f'<rect x="80" y="12" width="13" height="28" fill="{B}"/>'
         f'<path d="M6 56 L60 8 L114 56 L104 56 L104 108 L16 108 L16 56 Z" fill="{B}" stroke="{B}" '
         f'stroke-width="4" stroke-linejoin="round"/>'
         f'<path d="{HEART}" transform="translate(60 78) scale(1.35)" fill="{W}"/>')
    return g, 120, 112


def family_four():
    """Dad holding a baby, mom in a dress, holding hands with dad and with their 3-year-old."""
    dad = (f'<circle cx="44" cy="18" r="13" fill="{B}"/>'
           f'<path d="M27 36 Q44 30 61 36 L62 90 L26 90 Z" fill="{B}"/>'
           f'<path d="M27 88 L42 88 L40 148 L29 148 Z M46 88 L61 88 L59 148 L48 148 Z" fill="{B}"/>'
           + L(30, 42, 20, 66, 9) + L(58, 42, 76, 84, 8)
           + f'<circle cx="17" cy="52" r="8" fill="{B}"/><ellipse cx="20" cy="66" rx="11" ry="8" fill="{B}"/>')
    mom = (f'<ellipse cx="108" cy="28" rx="14" ry="18" fill="{B}"/><circle cx="108" cy="22" r="12" fill="{B}"/>'
           f'<path d="M97 42 Q108 37 119 42 L131 114 L85 114 Z" fill="{B}"/>'
           + L(101, 114, 100, 148, 7) + L(115, 114, 116, 148, 7)
           + L(98, 48, 78, 84, 7) + L(118, 48, 138, 88, 6))
    kid = (f'<circle cx="156" cy="84" r="11" fill="{B}"/>'
           f'<path d="M147 98 Q156 93 165 98 L168 126 L144 126 Z" fill="{B}"/>'
           + L(151, 126, 150, 148, 7) + L(161, 126, 162, 148, 7) + L(148, 102, 139, 89, 6))
    return dad + mom + kid, 172, 152


def tent():
    g = (f'<path d="M14 102 L66 14 L118 102 Z" fill="{B}" stroke="{B}" stroke-width="4" stroke-linejoin="round"/>'
         f'<path d="M66 42 L48 102 L66 102 Z" fill="{W}"/>'
         f'<path d="M66 42 L84 102 L74 102 Z" fill="{W}"/>'
         + L(66, 14, 66, 4, 3)
         + f'<path d="M66 4 L80 8 L66 12 Z" fill="{B}"/>'
         f'<path d="M140 30 L124 62 L132 62 L120 84 L130 84 L118 102 L162 102 L150 84 L160 84 L148 62 L156 62 Z" fill="{B}"/>'
         + L(4, 104, 170, 104, 3))
    return g, 172, 108


OPTIONS = [
    ("Current · boy and toddler", R.child_and_baby(), (100, 84)),
    ("Little house with a heart", house_heart(), (92, 76), 196),
    ("Family of four", family_four(), (130, 86)),
    ("Tent", tent(), (118, 66)),
]

if __name__ == "__main__":
    R.STYLE.update({"fam": "Sacramento", "stroke": 2.4, "track": 0, "size": None, "comp": 0.6, "cap_gap": 0})
    tiles, labels = [], []
    for i, (name, sym, box, *cy) in enumerate(OPTIONS):
        sv = R.arc_design("Kirstin", "Phil", sym, box, *cy)
        (S.LASER / f"kirstin_phil_{i + 1:02d}_{S.slug(name)}.svg").write_text(sv)
        tiles.append(S.ornament(sv, seed=640 + i))
        labels.append(f"{i + 1} · {name}")
    K.sheet(tiles, labels, "33_kirstin_phil_options.jpg", "Kirstin & Phil — symbol options")
    print("done")
