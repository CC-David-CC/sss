"""Plot the registered staged packet histories using one common percent scale."""

import argparse

from .reader_substeps_trajectories import SEEDS, extended_cohort, require


def chart(end):
    runs, steps = extended_cohort(end)
    ticks = steps[1:]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 686" width="1200" height="686"',
           ' role="img" aria-labelledby="title desc">',
           f'<title id="title">Staged packet readers through {end:,} updates</title>',
           '<desc id="desc">Fresh development percentages. Each seed has a separate column. '
           'Upper panels show familiar programs and lower panels show omitted BA. '
           'The first point is before composition practice. Retention starts one interval later.</desc>',
           '<rect width="1200" height="686" fill="#fffdf8"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#172f3c">']

    def label(x, y, text, size=14, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
                   f'font-size="{size}" font-weight="{weight}">{text}</text>')

    colors = ("#00577e", "#bb490c", "#593e92")
    names = ("Original correct", "Strict on all six views", "Strict here and at prior reading")

    def series(points, index):
        color = colors[index]
        coords = " ".join(f"{x},{y:.2f}" for x, y in points)
        dash = ("none", "8 4", "2 4")[index]
        out.append(f'<polyline points="{coords}" fill="none" stroke="{color}" '
                   f'stroke-width="2.8" stroke-dasharray="{dash}"/>')
        for x, y in points:
            if index == 1:
                out.append(f'<rect x="{x-5}" y="{y-5:.2f}" width="10" height="10" '
                           f'fill="#fffdf8" stroke="{color}" stroke-width="2"/>')
            else:
                radius = 7 if index == 0 else 3.5
                out.append(f'<circle cx="{x}" cy="{y:.2f}" r="{radius}" fill="{color}"/>')

    label(32, 41, "What lasted after the switch to two reads?", 28, 700)
    label(32, 72, "Fresh development groups (%)    /    48 tables per seed    /    Stopped answers", 16)
    for i, x in enumerate((38, 314, 633)):
        series([(x, 103), (x+35, 103)], i)
        label(x+51, 108, names[i], 15)
    for j, (name, family, n) in enumerate((("AA, AB, BB", "familiar", 1728), ("BA", "omitted", 576))):
        top = 187+237*j
        label(30, top+51, name, 16, 700)
        label(30, top+77, ("Practiced", "Omitted")[j])
        label(30, top+102, f"n = {n:,}")
        for col, seed in enumerate(SEEDS):
            start = 202+348*col
            xs = [start+i*280//(len(ticks)-1) for i in range(len(ticks))]
            if not j:
                label(start+140, top-28, f"Seed {seed}", 18, 700, "middle")
            for pct in (0, 25, 50, 75, 100):
                y = top+164-1.64*pct
                out.append(f'<path d="M{start} {y:.1f}h280" stroke="#ccd6d5"/>')
                if pct % 50 == 0:
                    label(start-14, y+5, str(pct), 13, anchor="end")
            curves = [[], [], []]
            for x, step, block in zip(xs, ticks, runs[seed][1:], strict=True):
                row = block["rows"][-1]
                cell = row["scores"]["fresh"]["native"]["cells"][family]
                require(row["step"] == step and cell["membership"]["n"] == n, "Wrong series")
                q = cell["stages"][-1]
                values = [q["exact"], q["strict"]]
                if step != ticks[0]:
                    values.append(cell["change"]["retained"])
                require(values == sorted(values, reverse=True) and 0 <= values[-1] <= values[0] <= n,
                        "Impossible retained score")
                for curve, count in zip(curves, values):
                    curve.append((x, top+164-164*count/n))
                if len(ticks) > 5 and step not in (ticks[0], ticks[-1]) and ticks.index(step) % 2:
                    continue
                label(x, top+192, f"{step:,}", 12, anchor="middle")
            for i, curve in enumerate(curves):
                series(curve, i)
    label(32, 660, "Total updates    /    Composition begins after 24,576    /    Adjacent readings are 12,288 updates apart", 15)
    return "\n".join(out+["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int, choices=(61440, 73728, 86016, 98304))
    print(chart(parser.parse_args().end), end="")
