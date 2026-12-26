"""Render aggregate T3 learning curves from the checked continuations and r16 anchors."""

import argparse
from pathlib import Path
from statistics import mean

from .t3_round32 import anchors, read, verify


def render(block):
    prior = anchors()
    arms = {k: [] for k in (2, 3)}
    for run in verify(block)["runs"]:
        k = run["k"]
        rows = prior[run["seed"], k]["rounds"] + run["rounds"]
        series = []
        for r in rows:
            series.append(dict(seconds=r["seconds"]/60, tokens=r["tokens"]/1e6, exact=r["exact"]*100/675,
                               fresh=r["fresh"]*100/168, retained=r["retained"]*100/675))
        arms[k].append(series)
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="824" viewBox="0 0 1024 824">',
             '<title>Three-pass model accuracy by training exposure and elapsed training time</title>',
             '<rect width="100%" height="100%" fill="#fafbfc"/>',
             '<g font-family="sans-serif" fill="#23334a" font-size="14">',
             '<text x="48" y="38" font-weight="bold" font-size="23">Three passes through round 32</text>',
             '<text x="48" y="64">Each line averages three seeds at the same round. Thin lines show individual runs.</text>']
    colors = {2: "#ad4a00", 3: "#006691"}
    for k, x in ((2, 738), (3, 862)):
        lines.extend([f'<path d="M{x} 34h32" stroke="{colors[k]}" stroke-width="4"/>',
                      f'<text x="{x+39}" y="39">K{k}</text>'])
    for j, (axis, title) in enumerate((("tokens", "Nonpadding tokens (millions)"), ("seconds", "Training minutes"))):
        x0 = 72+j*485
        xmax = max(row[-1][axis] for runs in arms.values() for row in runs)
        extent = max(1, int(xmax/4)+1)*4
        lines.append(f'<text x="{x0+202}" y="99" text-anchor="middle" font-weight="bold">{title}</text>')
        for i, (metric, label) in enumerate((("exact", "Level 0 correct"), ("fresh", "Fresh correct"),
                                            ("retained", "Level 0 correct in consecutive rounds"))):
            y0 = 146+i*221
            lines.append(f'<text x="{x0}" y="{y0-14}">{label}</text>')
            for q in range(5):
                x, y = x0+101*q, y0+150-37.5*q
                lines.extend([f'<path d="M{x0} {y}h404" stroke="#dce1e8"/>',
                              f'<text x="{x0-9}" y="{y+5}" text-anchor="end">{10*q}%</text>',
                              f'<text x="{x}" y="{y0+170}" text-anchor="middle">{extent*q//4}</text>'])
            for k, runs in arms.items():
                data = [[(x0+404*r[axis]/extent, y0+150-3.75*r[metric]) for r in run] for run in runs]
                mid = [(mean(x for x, y in t), mean(y for x, y in t)) for t in zip(*data, strict=True)]
                for seq in [*data, mid]:
                    points = " ".join(f"{x:.2f},{y:.2f}" for x, y in seq)
                    w, opacity = (3, 1) if seq is mid else (1, .45)
                    lines.append(f'<polyline fill="none" stroke="{colors[k]}" stroke-width="{w}" '
                                 f'opacity="{opacity}" points="{points}"/>')
    lines.append('<text x="48" y="808">Fresh cases change each round. Retention uses all 675 fixed cases as denominator. Timing excludes scoring and saves.</text>')
    lines.append('</g></svg>')
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    chart = render(read(args.source))
    with args.output.open("x") as f:
        f.write(chart)
