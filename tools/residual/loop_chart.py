"""Render the same checkpoint series as the offline loop explorer, without a service."""

import argparse
from pathlib import Path
from xml.sax.saxutils import escape
from sss.suites.ascii_school.residual_report import read, require


def render(data):
    colors = {"base": "#70627f", "inner3": "#007365", "full3": "#ba4c20"}
    names = {"base": "Single pass", "inner3": "Middle four", "full3": "All eight"}
    arms = data["arms"]
    n = data["audits"][-1]["round"]
    require(
        n >= 4 and all(len(r["rows"]) == n for r in arms.values()),
        "Incomplete comparison",
    )
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="t d" viewBox="0 0 1040 532">',
        '<title id="t">Training progress by loop placement</title>',
        '<desc id="d">New tables. The left panel shows correct answers minus wrong answers. The right panel requires correct answers and timely stops. One training seed.</desc>',
        '<rect width="1040" height="532" rx="18" fill="#f6f8f9"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#142b39">',
    ]

    def text(x, y, s, size=16, w=400, anchor="start"):
        svg.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{w}">{escape(str(s))}</text>'
        )

    text(34, 44, "Learning when to continue", 29, 700)
    text(
        34,
        75,
        "30.48M weights   /   seed 4201   /   216 questions per round   /   new terminal values",
        16,
    )
    for j, k in enumerate(("inner3", "full3", "base")):
        x = 34 + j * 179
        svg.append(
            f'<rect x="{x}" y="96" width="20" height="6" rx="3" fill="{colors[k]}"/>'
        )
        text(x + 28, 105, names[k], 15, 600)
    for i, title in enumerate(("Correct minus wrong", "Correct and stopped on time")):
        x = 85 + 504 * i
        lo = -216 if i == 0 else 0

        def point(a, b):
            return round(x + 398 * (a - 1) / (n - 1), 2), round(
                404 - 224 * (b - lo) / (216 - lo), 2
            )

        text(x, 151, title, 20, 700)
        for j in range(5):
            v = lo + j * (216 - lo) // 4
            _, yy = point(1, v)
            color = "#758893" if v == 0 else "#d4dfe3"
            svg.append(f'<path d="M{x} {yy} h398" stroke="{color}"/>')
            text(x - 10, yy + 5, v, 14, 400, "end")
        for a in [1, *range(4, n + 1, 4)]:
            text(point(a, 0)[0], 429, a, 14, 400, "middle")
        text(x + 198, 456, "Training round", 14, 600, "middle")
        for k in ("base", "full3", "inner3"):
            if i and k == "base":
                continue
            points = []
            for row in arms[k]["rows"]:
                split = row["new"]
                r = split.get("adaptive", split["one"])
                v = r["joint" if i else "net_points"]
                px, py = point(row["round"], v)
                points.append(f"{px},{py}")
                svg.append(
                    f'<circle cx="{px}" cy="{py}" r="3.1" fill="{colors[k]}"><title>{names[k]} · round {row["round"]} · {v}</title></circle>'
                )
            svg.append(
                f'<polyline points="{" ".join(points)}" fill="none" stroke="{colors[k]}" stroke-linejoin="round" stroke-width="2.6"/>'
            )
    text(
        34,
        497,
        "Zero net points means half right. The single-pass control has no stop decision.",
        16,
    )
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    chart = render(read(args.report))
    with args.output.open("x") as f:
        f.write(chart)
