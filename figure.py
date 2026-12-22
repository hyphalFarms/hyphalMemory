"""A standalone SVG. The illustrated right-side trial is always from the first seed."""

from math import degrees
from xml.sax.saxutils import escape

from analysis import Estimate
from experiment import CONDITIONS, PRE_LENGTH, Outcome
from growth import Tree, segments

INK, MUTED, TEAL = "#142f34", "#465e63", "#006e5c"
SLATE, RULE, PAPER, SHADE = "#75878e", "#c5ceca", "#fbfaf5", "#fae9c5"


def comparison(trees: dict[str, Tree], first: list[Outcome], estimates: list[Estimate],
               count: int, cue: bool) -> str:
    trial = [r for r in first if r.side == "right"]
    seed = trial[0].seed
    heading = "Growth after resource removal" if cue else "Growth without a resource"
    side = "formerly rewarded" if cue else "assigned"
    data = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 928" width="1280" height="928" '
        'role="img" aria-labelledby="title desc">',
        f'<title id="title">{heading}</title>',
        f'<desc id="desc">Seed {seed} with right half shaded. Old edges are gray, new edges green. '
        'Below, dots and bars show means and 95% bootstrap intervals across balanced seed blocks.</desc>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;font-variant-numeric:tabular-nums}'
        '.title{font-family:Georgia,"Times New Roman",serif}.tag{letter-spacing:2px}</style>',
        f'<rect width="1280" height="928" fill="{PAPER}"/>',
    ]

    def label(x, y, value, size=18, color=INK, bold=False, anchor="start", style=""):
        data.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                    f'font-weight="{700 if bold else 400}" text-anchor="{anchor}" '
                    f'class="{style}">{escape(str(value))}</text>')

    def line(x, y, x2, y2, color=RULE, width=1, dash="none"):
        data.append(f'<path d="M{x},{y} L{x2},{y2}" fill="none" stroke="{color}" '
                    f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def dot(x, y, radius, color):
        data.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>')

    def percent(value):
        return "n/a" if value is None else f"{value:.1%}"

    label(52, 39, "hyphalMemory", 21, TEAL, True)
    label(1228, 38, "HYPHAL FARMS   /   SIMULATION 01", 14, MUTED, True, "end", "tag")
    label(50, 96, heading, 48, INK, True, style="title")
    label(52, 139, f"Seed {seed}  /  Right-side trial", 19, MUTED)
    line(620, 133, 655, 133, SLATE, 4)
    label(666, 139, "Existing network", 17)
    line(830, 133, 865, 133, TEAL, 4)
    label(876, 139, "New growth", 17)
    data.append(f'<rect x="1012" y="123" width="28" height="18" fill="{SHADE}"/>')
    label(1050, 139, "Scored half-plane", 17)
    line(52, 162, 1228, 162)

    # Same origin and scale for all three trees. Nothing is clipped by the view.
    scale = min(177 / max(abs(n.xy.real) for tree in trees.values() for n in tree),
                142 / max(abs(n.xy.imag) for tree in trees.values() for n in tree))
    for i, row in enumerate(trial):
        x = 240 + 400 * i
        name = row.condition.capitalize()
        if row.condition == "rotated":
            name += f" ({degrees(row.rotation):.1f}°)"
        label(x - 188, 201, name, 22, bold=True)
        label(x + 188, 201, percent(row.score.share), 25, TEAL, True, "end")
        data.append(f'<rect x="{x - 188}" y="218" width="376" height="312" fill="#f1f3ef"/>')
        data.append(f'<rect x="{x}" y="218" width="188" height="312" fill="{SHADE}"/>')
        line(x, 218, x, 530, "#9c9277", 1.4, "5 5")
        parts = [[], []]
        for j, (a, b) in enumerate(segments(trees[row.condition])):
            parts[j >= PRE_LENGTH].append(
                f"M{x + a.real*scale:.2f},{374 - a.imag*scale:.2f}"
                f"L{x + b.real*scale:.2f},{374 - b.imag*scale:.2f}")
        for path, color, width in zip(parts, (SLATE, TEAL), (2.25, 2.7)):
            if path:
                data.append(f'<path d="{"".join(path)}" stroke="{color}" stroke-width="{width}" '
                            'fill="none" stroke-linecap="round"/>')
        dot(x, 374, 5.5, PAPER)
        dot(x, 374, 3.5, INK)

    label(52, 584, f"New length on the {side} side", 32, INK, True, style="title")
    label(52, 618, f"{estimates[0].n_blocks} of {count} complete seed blocks   /   "
          f"Left and right weighted equally   /   {trial[0].score.length:.0f} new units per network", 18, MUTED)
    label(974, 666, "MEAN", 14, MUTED, True, "end", "tag")
    label(1228, 666, "95% BOOTSTRAP CI", 14, MUTED, True, "end", "tag")
    for i in range(5):
        x = 215 + 160 * i
        label(x, 666, f"{25*i}%", 16, MUTED, i == 2, "middle")
        line(x, 677, x, 818, "#947337" if i == 2 else RULE, 1.4, "4 4" if i == 2 else "none")
    for i, row in enumerate(estimates[:3]):
        y = 701 + 47 * i
        color = TEAL if i == 0 else INK
        label(52, y + 6, CONDITIONS[i].capitalize(), 19, color, True)
        line(215, y, 855, y)
        if row.low is not None:
            lo, hi = 215 + 640 * row.low, 215 + 640 * row.high
            line(lo, y, hi, y, color, 3)
            for x in (lo, hi):
                line(x, y - 7, x, y + 7, color, 2)
        if row.mean is not None:
            dot(215 + 640 * row.mean, y, 5, color)
        label(974, y + 7, percent(row.mean), 21, color, True, "end")
        interval = "unavailable" if row.low is None else f"{percent(row.low)} to {percent(row.high)}"
        label(1228, y + 7, interval, 19, color, anchor="end")

    line(52, 842, 1228, 842)
    for i, row in enumerate(estimates[3:5]):
        x = 52 + 600 * i
        label(x, 873, f"Preserved minus {CONDITIONS[i+1]}", 18, INK, True)
        diff = "undefined" if row.mean is None else f"{100 * row.mean:+.1f} percentage points"
        if row.low is not None:
            diff += f"   (95% CI {100 * row.low:+.1f} to {100 * row.high:+.1f})"
        label(x, 903, diff, 18, TEAL)
    return "\n".join([*data, "</svg>", ""])
