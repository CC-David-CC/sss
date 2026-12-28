"""Compare stopped answers and retained six-view groups on fixed composition readings."""

import argparse

from .reader_substeps import require
from .reader_substeps_lag import FIRST, MILESTONES, STEP
from .reader_substeps_lag_groups import histories, outcome
from .reader_substeps_lag_panels import SEEDS


def plot(runs, end):
    require(tuple(runs) == SEEDS and end in MILESTONES, "Missing reader or unregistered milestone")
    steps = range(FIRST, end+1, STEP)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="680" '
           'viewBox="0 0 1240 680" role="img" aria-labelledby="heading desc">',
           f'<title id="heading">Practice fit and transfer through {end:,} updates</title>',
           '<desc id="desc">The upper row compares stopped answers to familiar programs '
           'on practice and fresh tables. The lower row shows fresh groups passing all '
           'six views twice in a row, separately for familiar programs and omitted BA. '
           'A vertical line marks first practice fit in each panel where observed.</desc>',
           '<rect width="1240" height="680" fill="#fffdf8"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#162d39">']

    def label(x, y, text, size=14, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
                   f'font-size="{size}" font-weight="{weight}">{text}</text>')

    def line(points, index):
        color = ("#ad460c", "#075977", "#075977", "#793d86")[index]
        dash = "7 4" if index in (0, 3) else "none"
        pairs = " ".join(f"{x},{y:.2f}" for x, y in points)
        out.append(f'<polyline points="{pairs}" fill="none" stroke="{color}" '
                   f'stroke-width="2.5" stroke-dasharray="{dash}"/>')
        for x, y in points:
            if index in (0, 3):
                out.append(f'<rect x="{x-5}" y="{y-5:.2f}" width="10" height="10" '
                           f'stroke="{color}" stroke-width="2" fill="#fffdf8"/>')
            else:
                out.append(f'<circle cx="{x}" cy="{y:.2f}" r="3.7" fill="{color}"/>')

    label(30, 42, "Does accuracy on fresh tables catch up after practice fit?", 27, 700)
    label(30, 74, "Staged packet readers  /  Percent correct  /  The vertical line marks "
          "the first reading with at least 95% familiar practice accuracy.", 16)
    for y, heading, detail in ((214, "Original", "Symbol + stop"), (454, "Retained", "All six views at")):
        label(26, y, heading, 19, 700)
        label(26, y+26, detail)
    label(26, 503, "both readings")
    for i, name in enumerate(("Practice", "Fresh", "Familiar", "Omitted BA")):
        y = 273+240*(i//2)+28*(i%2)
        line([(32, y), (58, y)], i)
        label(72, y+5, name, 13)
    for j, seed in enumerate(SEEDS):
        start = 242+350*j
        blocks = runs[seed]
        fit = outcome(blocks)["first_fit"]
        label(start+131, 123, f"Seed {seed}", 19, 700, "middle")
        curves = [[] for _ in range(4)]
        for top in (156, 396):
            for pct in (0, 25, 50, 75, 100):
                y = top+168-1.68*pct
                out.append(f'<path d="M{start} {y:.1f}h262" stroke="#ced8d6"/>')
                if pct % 50 == 0:
                    label(start-12, y+5, pct, 13, anchor="end")
        for k, (step, block) in enumerate(zip(steps, blocks, strict=True)):
            row = block["rows"][-1]
            require(block["design"]["seed"] == seed and row["step"] == step, "Misplaced point")
            x = start+round(262*k/(len(steps)-1))
            if fit == step:
                for top in (156, 396):
                    out.append(f'<path d="M{x} {top-4}v176" stroke="#53666d" stroke-dasharray="3 3"/>')
            if k in (0, len(steps)//2, len(steps)-1):
                label(x, 593, f"{step:,}", 13, anchor="middle")
            for i, n in enumerate((2304, 1728, 1728, 576)):
                split = "practice" if i == 0 else "fresh"
                name = "omitted" if i == 3 else "familiar"
                cell = row["scores"][split]["native"]["cells"][name]
                require(cell["membership"]["n"] == n, "Wrong denominator")
                if i >= 2 and k == 0:
                    continue
                count = cell["change"]["retained"] if i >= 2 else cell["stages"][-1]["exact"]
                require(type(count) is int and 0 <= count <= n, "Invalid count")
                if i >= 2:
                    require(count <= cell["membership"]["strict"], "Impossible retention")
                curves[i].append((x, 324+240*(i//2)-168*count/n))
        for i, points in enumerate(curves):
            line(points, i)
    label(30, 632, "Total updates  /  Readings every 12,288 updates  /  Retention starts at "
          "the second composition reading.", 15)
    label(30, 657, "Familiar programs AA, AB, BB  /  2,304 practice and 1,728 fresh requests  /  "
          "BA omitted from practice, 576 fresh requests.", 14)
    return "\n".join(out+["</g>", "</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end", type=int, choices=MILESTONES)
    milestone = p.parse_args().end
    print(plot(histories(milestone), milestone), end="")
