"""Small multiples for the controlled dialogue extension."""

from math import log
from .dialogue_extension import LONG, ROOT, SEEDS, read


def figure(data):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 900" role="img">',
           '<title>Whole move groups solved across three seeds and schedules</title>',
           '<rect width="1120" height="900" fill="#fafbf9"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#162b3f">']

    def label(x, y, value, size=14, anchor="start", bold=False):
        out.append(f'<text x="{x:.1f}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{650 if bold else 400}">{value}</text>')

    def line(x, y, end, color="#d3dde4", width=1, dash="none"):
        out.append(f'<path d="M{x} {y}H{end}" stroke="{color}" stroke-width="{width}" '
                   f'stroke-dasharray="{dash}"/>')

    label(36, 44, "Can the model answer after explanation training ends?", 29, bold=True)
    label(36, 75, "All eight versions must pass. Each run continues practicing answers to update 49,152.", 17)
    styles = [("always", "#00665b", "none", "Continued after 640"),
              ("early", "#c3430c", "7 4", "Stopped after 640"),
              ("never", "#5a62a1", "2 4", "Never taught explanations")]
    for x, (_, color, dash, title) in zip((36, 380, 716), styles):
        line(x, 110, x+44, color, 3, dash)
        label(x+54, 115, title, 16)

    steps = [640]+[t for t in LONG if t >= 1152]

    def offset(t):
        return 265*log(t/640)/log(49152/640)

    for col, seed in enumerate(SEEDS):
        x = 177+col*320
        label(x+132, 162, f"Seed {seed}", 18, "middle", True)
        for i, model in enumerate(("packet", "sequence")):
            for j, metric in enumerate(("answer", "joint")):
                top = 187+334*i+151*j
                if col == 0:
                    label(30, top+41, model.title(), 18, bold=True)
                    label(30, top+66, "Answer" if j == 0 else "Both turns", 15)
                for tick in (0, 24, 48):
                    y = top+108-2.25*tick
                    line(x, y, x+265)
                    label(x-9, int(y)+5, tick, 13, "end")
                for arm, color, dash, _ in styles:
                    series = data[seed, model, arm]
                    xy = [(x+offset(t), top+108-2.25*series[t][metric]) for t in steps]
                    points = " ".join(f"{u:.1f},{v:.1f}" for u, v in xy)
                    out.append(f'<polyline points="{points}" stroke="{color}" fill="none" '
                               f'stroke-dasharray="{dash}" stroke-width="2.8"/>')
                    for u, v in xy:
                        out.append(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="2.8" fill="{color}"/>')
                if j:
                    for t in (640, 2048, 8192, 49152):
                        label(x+offset(t), top+135, f"{t:,}", 13, "middle")
    line(30, 500, 1085)
    label(36, 846, "Training updates on a log scale   ·   48 groups per panel   ·   Points mark scheduled readings", 16)
    label(36, 874, "The two lower curves in each both-turn panel overlap at zero. The panels use the same development cases.", 15)
    return "\n".join(out+["</g></svg>", ""])


if __name__ == "__main__":
    print(figure(read()), end="")
