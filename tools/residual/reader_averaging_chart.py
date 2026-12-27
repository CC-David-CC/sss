"""Small multiples of the two AdamW update rules on the same question banks."""

from html import escape

from sss.suites.ascii_school.reader_averaging_study import METHODS, READINGS, SEEDS, STEPS

INK = "#182f45"
MUTED = "#455f76"
TEAL = "#006b67"
RUST = "#b44809"
RULES = (("Mean gradient", TEAL), ("Mean update", RUST))
PANELS = (("Practice", "practice/familiar", 2304),
          ("Fresh, trained orders", "fresh/familiar", 1728),
          ("Fresh, unseen BA", "fresh/omitted", 576))


def progress(cells):
    """Show every seed separately. Only count a retained group from actual item transitions."""
    title = "Should we average gradients or the updates they produce?"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="920" '
           'viewBox="0 0 1140 920" role="img" aria-labelledby="title desc">',
           f'<title id="title">{title}</title>',
           '<desc id="desc">The top row counts retained six-view groups. Small multiples '
           'compare exact original answers at five readings for each starting model. '
           'All values appear in the accompanying tables.</desc>',
           '<rect width="1140" height="920" fill="#f1f5f7"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def label(x, y, text, size=15, color=INK, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')

    def point(x, y, index, text):
        node = (f'<rect x="{x-4}" y="{y-4}" width="8" height="8" '
                f'fill="#fff" stroke="{TEAL}" stroke-width="2">' if index == 0 else
                f'<circle cx="{x}" cy="{y}" r="3.4" fill="{RUST}">')
        closing = "</rect>" if index == 0 else "</circle>"
        out.append(node+"<title>"+escape(text)+"</title>"+closing)

    def line(points, index):
        shape = ' stroke-dasharray="7 4"' if index else ""
        out.append(f'<polyline points="{points}" fill="none" stroke="{RULES[index][1]}" '
                   f'stroke-width="2.5"{shape}/>')

    label(28, 40, title, 27, weight=700)
    label(29, 70, "30.45M parameters   /   Three views of each request   /   2,304 updates from a shared starting point per pair",
          16, MUTED)
    label(28, 110, "BA retained across all six views at updates 1,728 and 2,304", 20, weight=700)
    label(1110, 110, "Groups out of 576", color=MUTED, anchor="end")
    for col, seed in enumerate(SEEDS):
        x = 25+368*col
        out.append(f'<rect x="{x}" y="126" width="352" height="98" rx="10" fill="#fff"/>')
        label(x+15, 156, f"Parent {seed}", 17, weight=700)
        for i, method in enumerate(METHODS):
            rec = cells.get((seed, method))
            value = (rec["rows"][-1]["metrics"]["fresh/omitted"]["transition"]["strict"]["kept"]
                     if rec else "Pending")
            rule, color = RULES[i]
            y = 183+26*i
            point(x+21, y-5, i, rule)
            label(x+36, y, rule, 16, color)
            label(x+328, y, value, 18, color, 700, "end")

    label(28, 262, "Exact answers on the original questions", 20, weight=700)
    for i, (name, color) in enumerate(RULES):
        x = 705+212*i
        line(f"{x},256 {x+38},256", i)
        point(x+19, 256, i, name)
        label(x+49, 262, name, 16, color, 700)

    for col, (name, key, total) in enumerate(PANELS):
        left = 25+368*col
        label(left+176, 296, f"{name}  /  {total:,}", 16, INK, 700, "middle")
        for j, seed in enumerate(SEEDS):
            y = 309+j*175
            out.append(f'<rect x="{left}" y="{y}" width="352" height="165" rx="10" fill="#fff"/>')
            label(left+12, y+24, seed, 14, MUTED, 700)
            for percent in (0, 50, 100):
                yp = y+133-percent
                label(left+55, yp+4, f"{percent}%", 12, MUTED, anchor="end")
                out.append(f'<path d="M {left+69} {yp} h 249" stroke="#d6e1e8" fill="none"/>')
            xs = [left+69+249*offset/STEPS for offset in READINGS]
            for xp, step in zip(xs, READINGS, strict=True):
                label(xp, y+155, f"{step:,}", 12, MUTED, anchor="middle")
            paths, markers = [], []
            for i, method in enumerate(METHODS):
                rec = cells.get((seed, method))
                rule, color = RULES[i]
                if not rec:
                    label(left+117+127*i, y+23, "Pending", 13, color, 700, "middle")
                    continue
                counts = [r["metrics"][key]["count"]["exact"] for r in rec["rows"]]
                label(left+117+127*i, y+23, f"End {counts[-1]:,}", 13, color, 700, "middle")
                xy = [(x, y+133-c*100/total) for x, c in zip(xs, counts, strict=True)]
                paths.append((" ".join(f"{x},{v:.2f}" for x, v in xy), i))
                markers.extend((x, v, i, f"{seed} {rule} at {step:,} updates, {num:,}/{total:,}")
                               for (x, v), num, step in zip(xy, counts, READINGS, strict=True))
            for points, index in paths:
                line(points, index)
            for marker in markers:
                point(*marker)

    label(28, 861, "Horizontal axis shows additional updates. Each line starts at the restored weights. End counts include a stop.",
          15, MUTED)
    label(28, 889, "Practice uses AA, AB and BB. A single correct answer on BA can fail after a table edit or a new label.",
          15, MUTED)
    return "\n".join([*out, "</g></svg>", ""])
