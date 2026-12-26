"""Plot paired packet results from the published aggregate readings."""

from math import log
from .number_results import PUBLIC, NUMERIC, ROUTED, READINGS, SEEDS, STARTS, read


def figure(numbers, routes):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 900" role="img">',
           '<title>Learning to select, answer and count a requested color</title>',
           '<rect width="1120" height="900" fill="#fbfbf8"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#142f43">']

    def text(x, y, s, size=14, anchor="start", bold=False):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{650 if bold else 400}">{s}</text>')

    def line(x, y, width, stroke="#d3dce0", thick=1, dash="none"):
        out.append(f'<path d="M{x} {y}h{width}" stroke="{stroke}" stroke-width="{thick}" '
                   f'stroke-dasharray="{dash}"/>')

    teal, clay, blue = "#00776d", "#bc460f", "#545a98"
    text(36, 45, "Learning which packet matters and using its contents", 30, bold=True)
    text(36, 77, "Seed 7310    /    48 groups in each panel    /    All versions must pass, including the end marker", 17)
    for i, (x, color, title) in enumerate(((36, teal, "Taught reference"), (364, clay, "Comparison"),
                                           (670, blue, "Selection with continued teaching"))):
        line(x, 114, 38, color, 3, ("none", "8 4", "2 4")[i])
        text(x+47, 119, title, 16)
    steps = [n for n in READINGS if n >= 32]

    def offset(t):
        return 396*log(t/32)/log(12288/32)

    for col, start in enumerate(STARTS):
        x = 87+col*541
        text(x+198, 166, ("From scratch", "After stories and dialogue")[col], 21, "middle", True)
        for i, name in enumerate(("Owner and answer", "Three requested colors")):
            y = 216+226*i
            text(x, y-16, name, 16, bold=True)
            for count in (0, 12, 24, 36, 48):
                line(x, y+144-3*count, 396)
                text(x-11, y+149-3*count, count, 14, "end")
            for t in (32, 128, 384, 1536, 6144, 12288):
                text(f"{x+offset(t):.2f}", y+166, f"{t:,}", 12, "middle")
            conditions = (("taught", "joint"), ("withdraw", "joint"), ("taught", "location"))
            if i:
                conditions = (("taught-varied", "learned"), ("taught", "learned"))
            for j, (treatment, key) in enumerate(conditions):
                data = routes[f"route-7310-{start}-{treatment}"]
                color = (teal, clay, blue)[j]
                dash = ("none", "8 4", "2 4")[j]
                points = []
                for t in steps:
                    r = data[t]
                    count = r[key] if i else r["count_"+key]+r["story_"+key]
                    points.append((x+offset(t), y+144-3*count))
                path = " ".join(f"{a:.2f},{b}" for a, b in points)
                out.append(f'<polyline points="{path}" stroke="{color}" stroke-width="3" '
                           f'fill="none" stroke-dasharray="{dash}"/>')
                for a, b in points:
                    out.append(f'<circle cx="{a:.2f}" cy="{b}" r="2.6" fill="{color}"/>')
    text(560, 647, "Top comparison ends row teaching at 384. Bottom compares varied requests with red-only practice.", 16, "middle")
    text(560, 673, "Horizontal axes show training updates on a log scale. See the tables for readings before 32.", 15, "middle")
    line(36, 698, 1048)
    text(36, 733, "Separate mixed lessons at 12,288 updates", 21, bold=True)
    text(36, 762, "Correct out of 48 per seed. Each arrow goes from scratch to the language checkpoint start.", 16)
    for i, (skill, label) in enumerate((("addition", "Digit addition"), ("words", "Word addition"),
                                         ("story", "Story problems"))):
        x = 42+357*i
        text(x, 807, label, 17, bold=True)
        for j, seed in enumerate(SEEDS):
            a, b = [numbers[f"num-{seed}-packet-{s}-mixed"][12288]["clean_"+skill] for s in STARTS]
            text(x+100*j, 836, seed)
            text(x+100*j, 864, f"{a} → {b}", 18, bold=True)
    return "\n".join(out+["</g></svg>", ""])


if __name__ == "__main__":
    print(figure(read(PUBLIC/"numbers.csv", NUMERIC), read(PUBLIC/"selection.csv", ROUTED)), end="")
