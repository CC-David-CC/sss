"""Draw aligned operation and row comparisons from the frozen reader score table."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from sss.suites.ascii_school.reader_key_rank import require
from .reader_relabel import METRICS, NAMES, POLICIES
from .reader_relabel_tables import N, PANELS, SEEDS, STARTS

COLORS = ("#334c70", "#a24a14", "#007361")
STYLES = ("groups", "locations")
RENAMING = ("Original names", "Exchange every request", "Exchange BA only")
PROGRAMS = ("BA", "AB", "AA", "BB")
LOCATIONS = (("first", "First row"), ("second", "Second row"),
             ("exact", "Answer and stop"), ("rows_and_exact", "Both rows and answer"))


def index(rows):
    """Require all original readers and policies, even for a one-panel chart."""
    cells = {}
    for r in rows:
        key = (int(r["switch"]), int(r["seed"]), r["panel"], r["program"], r["policy"])
        require(key not in cells and int(r["n"]) == N, "Duplicate or different sample size")
        c = {field: int(r[field]) for field in METRICS}
        require(all(0 <= v <= N for v in c.values()) and c["strict"] <= c["exact"]
                and max(0, c["first"]+c["second"]-N) <= c["both_rows"] <= min(c["first"], c["second"])
                and max(0, c["both_rows"]+c["exact"]-N) <= c["rows_and_exact"] <= min(c["both_rows"], c["exact"]),
                "Impossible score")
        cells[key] = c
    require(cells.keys() == set(product(STARTS, SEEDS, PANELS, NAMES, POLICIES)), "Incomplete set of readers")
    for key in product(STARTS, SEEDS, PANELS, NAMES):
        for policy, rewritten in (("to_ab", "BA"), ("to_ba", "AB")):
            same = "global" if key[-1] == rewritten else "direct"
            for m in METRICS:
                if m not in ("strict", "first_edit", "second_edit", "alternative"):
                    require(cells[(*key, same)][m] == cells[(*key, policy)][m], "Unmatched original")
    return cells


def chart(rows, panel, style):
    require(panel in PANELS and style in STYLES, "Unexpected chart")
    cells = index(rows)
    groups = style == "groups"
    if groups:
        title = "Which requests survive all six checks?"
        detail = "One original plus five edits must all pass. The caller decides whether to exchange names on each view."
        columns = [(p, "strict", f"{p[0]} → {p[1]}") for p in PROGRAMS]
        footer = ("An edit to AA or BB can ask for BA. Rewriting that edit can rescue the group while leaving the original unchanged.",
                  "The dotted marker is 90% of 576. A reader needs at least 519 complete groups to reach it.")
    else:
        title = "Where does the B → A result change?"
        detail = "Exchange A and B in the instructions and table together. The same two rows, in the same order, still give the answer."
        columns = [("BA", m, label) for m, label in LOCATIONS]
        footer = ("Each column scores the same 576 original starts. Row probes measure location. A correct probe alone cannot show use.",
                  "The last column requires both locations and the stopped answer to be correct on the same start.")
    count = 3 if groups else 2
    height = 940 if groups else 820
    pitch = 98 if groups else 78
    h = height-79
    body = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1216 {height}" width="1216" height="{height}" '
            'role="img" aria-labelledby="title desc">',
            f'<title id="title">{title} {panel.title()} panel</title>',
            f'<desc id="desc">{detail} Six readers at 73,728 updates. Counts out of 576. '
            f'Bar order from the top is {", ".join(RENAMING[:count])}.</desc>',
            '<g font-family="DejaVu Sans,sans-serif">']

    def text(x, y, words, size=15, bold=False, ink="#19354b", anchor="start"):
        body.append(f'<text x="{x}" y="{y}" fill="{ink}" font-size="{size}" text-anchor="{anchor}" '
                    f'font-weight="{700 if bold else 400}">{escape(str(words))}</text>')

    def rect(x, y, w, size, fill):
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{size}" fill="{fill}"/>')

    rect(0, 0, 1216, height, "#fff")
    text(29, 37, title, 26, True)
    text(1185, 35, f"{panel.title()}   /   576 starts per reader", 16, True, anchor="end")
    text(29, 69, detail, 16)
    for j in range(count):
        x = (29, 263, 535)[j]
        rect(x, 94, 21, 11, COLORS[j])
        text(x+31, 105, RENAMING[j], 15, True, COLORS[j])
    text(1185, 105, "Frozen at 73,728 updates", 15, anchor="end")
    text(29, 145, "Seed", 16, True)
    xs = [135+266*j for j in range(4)]
    for x, (_, _, header) in zip(xs, columns, strict=True):
        text(x, 145, header, 17, True)
    for n, switch in enumerate(STARTS):
        base = 159+(54+3*pitch)*n
        rect(22, base, 1172, 33, "#deefec")
        text(31, base+22, f"Composition practice began at update {switch:,}", 16, True)
        for z, seed in enumerate(SEEDS):
            line = base+46+pitch*z
            rect(22, line-7, 1172, pitch-5, "#f7f9fc" if z != 1 else "#fff")
            text(32, line+pitch//2, seed, 17, True)
            for x, (prog, metric, _) in zip(xs, columns, strict=True):
                for j in range(count):
                    y = line+7+j*25
                    value = cells[switch, seed, panel, prog, POLICIES[j]][metric]
                    body.append(f'<g><title>{switch} / {seed} / {prog} / {metric} / '
                                f'{RENAMING[j]} / {value} of {N}</title>')
                    rect(x, y, 186, 13, "#dfe6eb")
                    rect(x, y, round(value*186/N, 3), 13, COLORS[j])
                    text(x+229, y+13, value, 16, True, COLORS[j], "end")
                    body.append("</g>")
                if groups:
                    mark = x+167.4
                    body.append(f'<path d="M {mark} {line+2} v 73" stroke="#182f41" stroke-width="1.5" '
                                'stroke-dasharray="2 3"/>')
    rect(22, h, 1172, 1, "#96b9bd")
    for j, sentence in enumerate(footer):
        text(29, h+29+25*j, sentence, 15)
    return "\n".join(body+["</g>", "</svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("scores", type=Path)
    cli.add_argument("panel", choices=PANELS)
    cli.add_argument("style", choices=STYLES)
    args = cli.parse_args()
    with args.scores.open(encoding="utf-8", newline="") as stream:
        sys.stdout.write(chart(csv.DictReader(stream), args.panel, args.style))
