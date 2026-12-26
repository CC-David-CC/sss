"""Plot the three taught runs per start and a separate matched withdrawal pair."""

from math import log2

from . import number_results as previous
from .packet_replication import READINGS, R_HEADER, SELECT, read, validate_selection


def figure():
    original = previous.read(previous.PUBLIC/"selection.csv", previous.ROUTED)
    recent = read(SELECT, R_HEADER, validate_selection)
    ink, grey, grid = "#152842", "#486077", "#d8e1e7"
    colors = ("#006b61", "#5745b1", "#bc5016")
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="738" viewBox="0 0 1120 738"',
           ' role="img" aria-labelledby="title desc" font-family="DejaVu Sans, sans-serif">',
           '<title id="title">Selecting and using the right fact in 48 groups</title>',
           '<desc id="desc">All six taught runs reach 48 at least once. In a separate pair, removing '
           'selection labels after update 384 leads to zero correct groups at update 12,288. '
           'Continued teaching ends with 48 correctly located and 47 fully solved groups.</desc>',
           '<rect width="1120" height="738" fill="#f5f8fa"/>']

    def label(x, y, text, size=14, color=ink, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{text}</text>')

    def line(x1, y1, x2, y2, color, width=1, dash="none"):
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                   f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def key(x, y, text, color, dash="none"):
        line(x, y-5, x+30, y-5, color, 3, dash)
        label(x+39, y, text, 14, grey, 600)

    def panel(x, y, title, runs, field, switch=False):
        svg.append(f'<rect x="{x}" y="{y}" width="521" height="244" rx="10" fill="white"/>')
        label(x+22, y+30, title, 17, ink, 700)
        left, bottom = x+48, y+200

        def at(step):
            return round(left+432*log2(step/32)/log2(12288/32), 2)

        for n in (0, 12, 24, 36, 48):
            line(left, bottom-3*n, left+432, bottom-3*n, grid)
            label(left-10, bottom-3*n+5, n, 13, grey, anchor="end")
        for step in (32, 128, 384, 1536, 6144, 12288):
            pos = at(step)
            if step == 384 and switch:
                line(pos, bottom-144, pos, bottom, grey, 1.5, "4 4")
            line(pos, bottom+3, pos, bottom+7, grey)
            label(pos, bottom+25, f"{step:,}", 13, grey, anchor="middle")
        for series, seed, start, treatment, color, dash in runs:
            points = []
            for t in READINGS:
                if t < 32:
                    continue
                if seed == 7310:
                    row = original[f"route-7310-{start}-{treatment}"][t]
                else:
                    row = recent[series, seed, start, treatment, t]
                passed = row["count_"+field]+row["story_"+field]
                points.append((at(t), bottom-3*passed))
            coords = " ".join(f"{px},{py}" for px, py in points)
            svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" '
                       f'stroke-width="2.7" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
            for px, py in points:
                svg.append(f'<circle cx="{px}" cy="{py}" r="3" fill="{color}"/>')

    label(30, 40, "When does the model select and use the right fact?", 26, ink, 700)
    label(30, 70, "Continued row teaching · groups passing both checks out of 48", 16, grey)
    for i, (color, dash) in enumerate(zip(colors, ("none", "8 4", "3 4"), strict=True)):
        key(773+106*i, 70, str(7310+i), color, dash)
    for start, x, title in (("zero", 30, "Random start"), ("continue", 569, "After stories and dialogue")):
        runs = [("original", 7310+i, start, "taught", c, d)
                for i, (c, d) in enumerate(zip(colors, ("none", "8 4", "3 4"), strict=True))]
        panel(x, 87, title, runs, "joint")
    label(30, 373, "Separate 7312 repeat · after language practice", 20, ink, 700)
    key(665, 373, "Keep teaching", colors[0])
    key(851, 373, "Stop after 384", colors[2], "7 4")
    runs = [("repeat", 7312, "continue", k, c, d) for k, c, d in
            (("taught", colors[0], "none"), ("withdraw", colors[2], "7 4"))]
    panel(30, 394, "Correct row on every view", runs, "location", True)
    panel(569, 394, "Correct row and complete answer on every view", runs, "joint", True)
    label(30, 674, "Training updates from 32 to 12,288 on a log scale. Dots show scheduled readings. Lines connect observations.", 15, grey)
    label(30, 706, "Each group requires five views. The same 24 counting and 24 arithmetic scenes recur at each reading.", 15, grey)
    return "\n".join([*svg, "</svg>"])+"\n"


if __name__ == "__main__":
    print(figure(), end="")
