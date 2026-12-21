"""Render the measured, matched pass transitions as a stand-alone SVG."""

import argparse
from pathlib import Path
from sss.suites.ascii_school.residual_report import read, require


def render(doc):
    svg = [
        '<svg viewBox="0 0 1160 646" width="1160" height="646" role="img" aria-labelledby="t d" xmlns="http://www.w3.org/2000/svg">',
        '<title id="t">Does another pass help?</title><desc id="d">The bars show how many wrong answers became right and how many right answers became wrong on matched queries at each pair of successive depths.</desc>',
        '<rect width="1160" height="646" fill="#f3f7f6"/><g fill="#123240" font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def text(x, y, val, size=15, weight=400, color="#123240", align="start"):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{align}">{val}</text>'
        )

    def bar(x, y, n, c):
        svg.append(f'<rect x="{x}" y="{y}" width="{n}" height="10" rx="3" fill="{c}"/>')

    reports = doc["reports"]
    vals = [
        m["all"][k]
        for seq in reports.values()
        for a in ("full3", "inner3")
        for m in seq[-1]["arms"][a]["new"]["moves"]
        for k in ("gained", "lost")
    ]
    unit = 125 / max(max(vals), 1)
    text(30, 42, "Does another pass help?", 30, 700)
    text(
        30,
        73,
        "30.48M model · round 24 · same 216 questions at every depth · all three seeds",
        18,
    )
    teal, red = "#006c64", "#b4491c"
    text(30, 109, "Recovered", 16, 700, teal)
    text(140, 109, "Wrong to right")
    text(350, 109, "Corrupted", 16, 700, red)
    text(460, 109, "Right to wrong")
    text(699, 109, "Net change", 16, 700)
    text(820, 109, "Recovered minus corrupted")
    for j, a in enumerate(("full3", "inner3")):
        y = 137 + j * 226
        svg.append(
            f'<rect x="24" y="{y}" width="1112" height="217" fill="white" rx="10"/>'
        )
        text(46, y + 34, ("All eight", "Middle four")[j], 19, 700)
        for step in range(4):
            x = 202 + 231 * step
            text(x, y + 34, f"Pass {step + 1} to {step + 2}", 17, 700)
            for index, s in enumerate(("4201", "4202", "4203")):
                top = y + 58 + index * 54
                require(reports[s][-1]["round"] == 24, "Mismatched horizon")
                r = reports[s][-1]["arms"][a]["new"]
                move = r["moves"][step]["all"]
                require(
                    move["net"]
                    == r["policies"][str(step + 2)]["correct"]
                    - r["policies"][str(step + 1)]["correct"],
                    "Transition mismatch",
                )
                if not step:
                    text(46, top + 19, "Seed " + s)
                for m, key in enumerate(("gained", "lost")):
                    n = move[key]
                    color = (teal, red)[m]
                    bar(x, top + 16 * m, n * unit, color)
                    text(x + n * unit + 4, top + 11 + 16 * m, n, 13, 700, color)
                text(
                    x + 205,
                    top + 20,
                    format(move["net"], "+d"),
                    18,
                    700,
                    teal if move["net"] >= 0 else red,
                    "end",
                )
    text(
        30,
        623,
        "Forced depths test the same weights. The learned stopping rule was trained for up to three passes.",
        16,
    )
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    content = render(read(a.source))
    with a.destination.open("x") as f:
        f.write(content)
