"""Measure what the marginal accuracy hides on matched packet readers."""

import argparse
from dataclasses import dataclass

from sss.suites.ascii_school.reader_substeps import panels
from .reader_ba_views import census
from .reader_substeps_curricula import SEEDS, cohort, compare, require, table
from .reader_substeps_program import joint, reordered, span

END = 36864
SCHEDULES = ("staged", "direct")


@dataclass(frozen=True)
class Changes:
    n: int
    kept: int
    lost: int
    gained: int
    order_flips: int
    key_flips: int
    key_both: int
    overlap: tuple[int, int]

    @property
    def same_wrong(self):
        # Unchanged two-token responses to a permutation with unchanged target.
        return self.n - self.order_flips - self.kept


def summarize(cells, size):
    """Only pool the four programs after bounding the overlap within each family."""
    require(set(cells) == {"familiar", "omitted"}, "Missing program family")
    scores, bounds = [], []
    key_flips = key_both = order_flips = 0
    for name, n in (("familiar", 3*size), ("omitted", size)):
        cell = cells[name]
        q = cell["stages"][-1]
        key, order = (q["edits"][kind] for kind in ("key", "order"))
        require(cell["membership"] == {"n": n, "strict": q["strict"]} and q["common"]["total"] == 6*n,
                "Changed panel")
        require(all(type(v) is int and 0 <= v <= n for v in (key["flips"], order["flips"])),
                "Invalid response changes")
        scores.append(q)
        bounds.append(joint(n, q["exact"], key["both"], order["both"], q["strict"]))
        key_flips += key["flips"]
        key_both += key["both"]
        order_flips += order["flips"]
    _, _, kept, lost, gained = reordered(*scores, size)
    require(lost+gained <= order_flips <= 4*size-kept, "Impossible change count")
    lower, upper = (sum(values) for values in zip(*bounds))
    return Changes(4*size, kept, lost, gained, order_flips, key_flips, key_both, (lower, upper))


def observations():
    staged, direct = (cohort("packet", s, END) for s in SCHEDULES)
    compare(staged, direct, "packet", "direct", END, "total")
    result = {}
    for panel, pairs in panels().items():
        size = census(pairs)
        for seed in SEEDS:
            for name, runs in zip(SCHEDULES, (staged, direct), strict=True):
                cells = runs[seed][-1]["rows"][-1]["scores"][panel]["native"]["cells"]
                result[panel, seed, name] = summarize(cells, size)
    return result


def counts(data):
    header = ("Panel|Seed|Practice plan|Groups|Kept|Lost|Gained|Order flips|Same wrong|"
              "Key flips|Key both|Three views")
    return table(header, [(*key, r.n, r.kept, r.lost, r.gained, r.order_flips, r.same_wrong,
                           r.key_flips, r.key_both, span(r.overlap)) for key, r in data.items()])


def chart(data):
    """A common zero and a common denominator for both edits and all runs."""
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="708" viewBox="0 0 1220 708" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">When should the answer change?</title>',
        '<desc id="desc">Staged and direct packet readers at 36,864 updates. '
        'Bars at left split successes by response to reordering. At right, correct key pairs '
        'are a subset of responses that changed. Each bar spans 2,304 fresh requests.</desc>',
        '<rect width="1220" height="708" fill="#fcfbf7"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#163145">',
    ]

    def label(x, y, value, size=16, anchor="start", weight=400, color="#163145"):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                     f'fill="{color}" font-weight="{weight}">{value}</text>')

    def bar(x, y, length, color, tip):
        if length:
            lines.append(f'<rect x="{x:.3f}" y="{y-10}" width="{length:.3f}" height="20" '
                         f'fill="{color}"><title>{tip}</title></rect>')

    teal, orange, blue, slate = "#007366", "#ac390c", "#345db2", "#63758f"
    label(36, 48, "When should the answer change?", 30, weight=700)
    label(36, 82, "30M packet readers    /    36,864 updates    /    2,304 fresh requests per run across all four programs", 18)
    label(203, 132, "Reorder the rows", 22, weight=700)
    label(203, 159, "The correct answer stays the same.", 17)
    label(751, 132, "Change the starting key", 22, weight=700)
    label(751, 159, "The correct answer must change.", 17)
    label(36, 203, "Seed", weight=700)
    label(100, 203, "Plan", weight=700)
    cols = ((540, "Kept", teal), (614, "Lost", orange), (698, "Gained", blue),
            (1077, "Flips", slate), (1180, "Both right", teal))
    for x, name, color in cols:
        label(x, 203, name, 15, "end", 700, color)
    for start, width in ((203, 264), (751, 248)):
        for frac in (0, .5, 1):
            x = start+width*frac
            label(x, 203, f"{frac:.0%}", 14, "middle", color="#455e6e")
            lines.append(f'<path d="M{x} 216v335" stroke="#d6dfe1" stroke-dasharray="3 5"/>')
    for i, seed in enumerate(SEEDS):
        y = 245+118*i
        label(36, y+6, seed, weight=700)
        for j, name in enumerate(SCHEDULES):
            row = data["fresh", seed, name]
            require(row.n == 2304, "Unequal bar scales")
            h = y+48*j
            label(100, h+6, name.title())
            prefix = f"{seed} {name}, "
            x = 203
            for left, width in ((x, 264), (751, 248)):
                lines.append(f'<rect x="{left}" y="{h-10}" width="{width}" height="20" fill="#e7ebee"/>')
            values = (row.kept, row.lost, row.gained, row.key_flips, row.key_both)
            for k, ((pos, legend, color), v) in enumerate(zip(cols, values, strict=True)):
                label(pos, h+6, f"{v:,}", 17, "end", 700, color)
                width = (264 if k < 3 else 248)*v/row.n
                bar(x if k < 3 else 751, h, width, color, prefix+f"{legend} {v:,}")
                x += width
        lines.append(f'<path d="M36 {y+83}h1144" stroke="#cbd6da"/>')
    label(36, 602, "Kept, lost and gained compare the same requests before and after row reordering.", 17)
    label(36, 635, "A flip changes either output token. Teal on the right counts flips with both answers and stops correct.", 17)
    label(36, 675, "Each track spans all 2,304 requests. Small counts can be narrower than one pixel.", 16, color="#455e6e")
    return "\n".join([*lines, "</g>", "</svg>"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--svg", action="store_true", help="Show fresh results as SVG")
    print((chart if parser.parse_args().svg else counts)(observations()))
