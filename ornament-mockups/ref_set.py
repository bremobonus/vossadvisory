"""Set modelled on the user's photo reference: name on top, silhouette in the middle, name below.

Usage: python3 ref_set.py <fonts_dir> <out_dir>
"""
import sys
from pathlib import Path

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import symbols as S  # noqa: E402
import styles as T  # noqa: E402
import knight as K  # noqa: E402

B, W = S.B, S.W
FAM = "Sacramento"


def teddy():
    g = f"""<g fill="{B}">
      <circle cx="30" cy="22" r="15"/><circle cx="90" cy="22" r="15"/>
      <circle cx="60" cy="46" r="31"/>
      <ellipse cx="60" cy="96" rx="33" ry="31"/>
      <ellipse cx="25" cy="88" rx="12" ry="23" transform="rotate(30 25 88)"/>
      <ellipse cx="95" cy="88" rx="12" ry="23" transform="rotate(-30 95 88)"/>
      <ellipse cx="33" cy="120" rx="19" ry="13"/><ellipse cx="87" cy="120" rx="19" ry="13"/></g>
    <g fill="{W}"><circle cx="30" cy="22" r="6"/><circle cx="90" cy="22" r="6"/>
      <ellipse cx="60" cy="58" rx="12" ry="9"/><circle cx="48" cy="40" r="3.6"/><circle cx="72" cy="40" r="3.6"/>
      <ellipse cx="33" cy="121" rx="8" ry="6"/><ellipse cx="87" cy="121" rx="8" ry="6"/></g>
    <circle cx="60" cy="54" r="4.2" fill="{B}"/>"""
    return g, 120, 134


def rabbit():
    g = f"""<g fill="{B}">
      <ellipse cx="72" cy="22" rx="8" ry="26" transform="rotate(-12 72 22)"/>
      <ellipse cx="90" cy="24" rx="8" ry="26" transform="rotate(16 90 24)"/>
      <ellipse cx="50" cy="96" rx="38" ry="32"/>
      <ellipse cx="80" cy="58" rx="23" ry="20"/>
      <circle cx="12" cy="100" r="11"/>
      <ellipse cx="42" cy="126" rx="24" ry="7"/><ellipse cx="80" cy="126" rx="14" ry="6"/></g>
    <circle cx="89" cy="53" r="3.2" fill="{W}"/>"""
    return g, 112, 134


def teddy_rabbit():
    tg, tw, th = teddy()
    rg, rw, rh = rabbit()
    return tg + f'<g transform="translate({tw + 22} 0)">{rg}</g>', tw + 22 + rw, th


def paddles():
    bx, by = 120, 16
    holes = "".join(f'<circle cx="{bx + 6.5 * __import__("math").cos(__import__("math").radians(a)):.1f}" '
                    f'cy="{by + 6.5 * __import__("math").sin(__import__("math").radians(a)):.1f}" r="1.7" fill="{W}"/>'
                    for a in range(0, 360, 60))
    return (S.paddle(-30, (120, 128)) + S.paddle(30, (120, 128))
            + f'<circle cx="{bx}" cy="{by}" r="12" fill="{B}"/>{holes}<circle cx="{bx}" cy="{by}" r="1.7" fill="{W}"/>'), 240, 130


def child_and_baby():
    """Older child walking, holding a toddler's hand (solid silhouette, no ground line)."""
    L = lambda x1, y1, x2, y2, w: (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{B}" '
                                   f'stroke-width="{w}" stroke-linecap="round"/>')
    g = (f'<circle cx="42" cy="17" r="15" fill="{B}"/>'
         f'<path d="M26 40 Q26 33 34 33 L50 33 Q58 33 58 40 L56 84 Q56 88 52 88 L32 88 Q28 88 28 84 Z" fill="{B}"/>'
         + L(29, 40, 22, 80, 10) + L(55, 40, 82, 92, 10)
         + L(36, 86, 26, 138, 13) + L(48, 86, 60, 138, 13)
         + f'<ellipse cx="22" cy="142" rx="10" ry="5" fill="{B}"/><ellipse cx="65" cy="142" rx="10" ry="5" fill="{B}"/>'
         f'<circle cx="98" cy="78" r="12" fill="{B}"/>'
         f'<ellipse cx="98" cy="108" rx="13" ry="18" fill="{B}"/>'
         + L(88, 100, 83, 92, 8) + L(108, 100, 113, 116, 7)
         + L(93, 120, 90, 140, 9) + L(103, 120, 107, 140, 9)
         + f'<ellipse cx="88" cy="143" rx="7" ry="4" fill="{B}"/><ellipse cx="109" cy="143" rx="7" ry="4" fill="{B}"/>')
    return g, 124, 148


COUPLES = [
    ("Lauren", "Amos", S.paw_single(), (120, 110)),
    ("Grace", "Mark", S.truck_trailer(), (220, 90)),
    ("Jill", "Chris", S.two_hummingbirds(), (230, 110)),
    ("Beth", "Alborz", paddles(), (210, 120)),
    ("Kirstin", "Phil", child_and_baby(), (150, 120)),
    ("Luca", "Kai", teddy_rabbit(), (210, 112)),
]


SIZE = min(T.fit(n, FAM, 236, 90, 200) for c in [("Lauren", "Amos"), ("Grace", "Mark"), ("Jill", "Chris"),
                                                   ("Beth", "Alborz"), ("Kirstin", "Phil"), ("Luca", "Kai")] for n in c)


def name(text, cy):
    el = T.txt(text, FAM, 200, cy, 400, 400, size=SIZE)
    # thicken the thin monoline script so it burns like the reference
    return el.replace(f'fill="{B}"', f'fill="{B}" stroke="{B}" stroke-width="2.4" stroke-linejoin="round"')


def design(a, b, sym, box):
    return S.svg_wrap(name(a, 104) + S.place(sym, cy=203, max_w=box[0], max_h=box[1]) + name(b, 302))


if __name__ == "__main__":
    tiles, labels = [], []
    for i, (a, b, sym, box) in enumerate(COUPLES):
        sv = design(a, b, sym, box)
        (S.LASER / f"refstyle_{a}_{b}.svg").write_text(sv)
        tiles.append(S.ornament(sv, seed=600 + i))
        labels.append(f"{a} & {b}")
    K.sheet(tiles, labels, "28_set_reference_style.jpg", "Names above and below · silhouette in the middle")
    print("done")
