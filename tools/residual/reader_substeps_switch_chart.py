"""Show how often correct locations and correct stopped answers coincide."""

import argparse

from .reader_substeps_field_switch import FORKS, SEEDS, STRIDE, load, locations, require

TOTAL = {"familiar": 1728, "omitted": 576}
LABELS = ("Both rows, correct", "Row miss, correct", "Both rows, wrong",
          "Second miss, wrong", "First miss, wrong")
COLORS = ("#006b61", "#62bdad", "#efb955", "#d36233", "#72345f")


def partition(cell, n):
    """Each original contributes once. Preserve answers obtained despite a location miss."""
    p = locations(cell, "native")
    exact = cell["stages"][-1]["exact"]
    bins = (p["exact_both"], exact-p["exact_both"], p["both"]-p["exact_both"],
            p["first_only"]-p["exact_first_only"], n-p["first"]-p["exact_first_miss"])
    require(n == cell["membership"]["n"] == cell["stages"][-1]["common"]["families"]
            and all(type(x) is int and x >= 0 for x in bins) and sum(bins) == n,
            "Different population or incomplete partition")
    return bins


def series(end):
    require(type(end) is int and STRIDE <= end <= FORKS[1]-FORKS[0] and end % STRIDE == 0,
            "Need a matched composition boundary")
    data = {}
    for fork in FORKS:
        runs = load(fork, fork+end)
        for seed in SEEDS:
            for family, n in TOTAL.items():
                data[seed, family, fork] = [
                    partition(b["rows"][0]["scores"]["fresh"]["native"]["cells"][family], n)
                    for b in runs[seed]]
    return data


def chart(data, end):
    """Adjacent bars share composition examples, with different preceding field budgets."""
    count = end//STRIDE
    require(1 <= count <= 8 and count*STRIDE == end and
            set(data) == {(s, f, a) for s in SEEDS for f in TOTAL for a in FORKS},
            "Missing comparison")
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="765" viewBox="0 0 1280 765"'
           ' role="img" aria-labelledby="title desc">',
           '<title id="title">Where do the two-read answers fail?</title>',
           '<desc id="desc">Pairs of stacked bars show the earlier and later switches on the same '
           'fresh requests. The bottom two segments together give exact stopped accuracy.</desc>',
           '<rect width="100%" height="100%" fill="#fffdf9"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#183246">']

    def label(x, y, text, size=14, anchor="start", weight=400):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{weight}">{text}</text>')

    label(36, 42, "Where do the two-read answers fail?", 28, weight=700)
    label(36, 76, "Each pair shows the earlier switch (left) and later switch (right) after the same composition batches.", 17)
    for j, (name, color) in enumerate(zip(LABELS, COLORS)):
        x = 36+245*j
        out.append(f'<rect x="{x}" y="104" width="18" height="18" fill="{color}"/>')
        label(x+26, 119, name, 15, weight=700)
    for col, seed in enumerate(SEEDS):
        for row, (family, n) in enumerate(TOTAL.items()):
            left, bottom = 81+410*col, 375+264*row
            family_name = "Familiar" if family == "familiar" else "Omitted BA"
            label(left, bottom-210, f"{seed}   /   {family_name}   /   {n:,}", 17, weight=700)
            for tick in range(5):
                y = bottom-48*tick
                label(left-9, y+5, f"{25*tick}%", 13, "end")
                out.append(f'<path d="M{left} {y}h340" stroke="#c7d4da"/>')
            for side, fork in enumerate(FORKS):
                curve = data[seed, family, fork]
                require(len(curve) == count, "Missing reading")
                for i, values in enumerate(curve):
                    require(len(values) == len(LABELS) and sum(values) == n and
                            all(type(x) is int and x >= 0 for x in values), "Invalid bar")
                    center = left+340*(i+.5)/count
                    width = min(44, 132/count)
                    x = center-width-1 if not side else center+1
                    if not side:
                        label(center, bottom+22, i+1, 14, "middle")
                    y = bottom
                    for amount, name, color in zip(values, LABELS, COLORS, strict=True):
                        height = 192*amount/n
                        y -= height
                        out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}"'
                                   f' fill="{color}"><title>{seed}, {family}, switch {fork}, '
                                   f'{(i+1)*STRIDE} composition updates, {name}, {amount}/{n}</title></rect>')
    label(36, 707, f"Composition blocks of 3,072 updates   /   Last reading at {end:,}   /   Each bar covers all fresh originals", 16)
    label(36, 737, "Both green segments count correct answers. For wrong answers the first missed location takes precedence.", 16)
    return "\n".join(out+["</g>", "</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("composition", type=int)
    end = p.parse_args().composition
    print(chart(series(end), end), end="")
