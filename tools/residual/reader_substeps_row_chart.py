"""Show reordered pairs alongside changed keys and strict BA retention."""

import argparse
from pathlib import Path

from .reader_substeps_row_report import ARMS, MILESTONES, REPORTS, SEEDS, analyze, blocks, require


def render(grid, end):
    """Plot only complete paired readings, preserving separate denominators."""
    rows = analyze(grid, end)["readings"]
    data = {(r["seed"], r["step"], r["arm"], r["orders"]): r for r in rows if r["panel"] == "fresh"}
    steps = sorted({r["step"] for r in rows})
    height = 228 + 3 * (44 + 86 * len(steps))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{height}" '
           f'viewBox="0 0 1120 {height}" role="img" aria-labelledby="title desc">',
           '<title id="title">Fresh answers after changing the practice layout</title>',
           '<desc id="desc">Three seeds. Each bar counts familiar originals answered correctly. '
           'The dark section also survived row reordering. Counts for changing the key and for '
           'strict withheld BA groups are shown separately.</desc>',
           '<rect width="100%" height="100%" fill="#fbfcfa"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#142f41">']

    def label(x, y, s, size=15, weight=400, align="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{align}">{s}</text>')

    label(30, 41, "Do fresh answers survive a change of row order?", 27, 700)
    label(30, 75, "Practice layout", 16, 700)
    for x, color, name in ((220, "#006b65", "Both orders correct"), (475, "#e8a14c", "Original only")):
        svg.append(f'<rect x="{x}" y="61" width="22" height="15" fill="{color}"/>')
        label(x+30, 75, name, 16)
    label(1090, 75, "Answer and stop required", 16, 400, "end")
    for x, name in ((30, "Updates"), (130, "Layout"), (255, "Familiar   /   1,728")):
        label(x, 118, name, 15, 600)
    for x, name in ((750, "Both / original"), (884, "Key pairs"), (1090, "BA strict / retained")):
        label(x, 118, name, 15, 600, "end")
    for i, seed in enumerate(SEEDS):
        top = 135 + i * (44 + 86 * len(steps))
        svg.append(f'<rect x="24" y="{top}" width="1072" height="28" rx="3" fill="#e6eeef"/>')
        label(30, top+20, f"Seed {seed}", 15, 700)
        for tick in range(3):
            label(255+165*tick, top+20, f"{tick*50}%", 13, 400, "middle")
        for j, step in enumerate(steps):
            y = top+53+86*j
            label(30, y, f"{step:,}", 15, 600)
            for k, arm in enumerate(ARMS):
                base = y+24*k
                f = data[seed, step, arm, "familiar"]
                b = data[seed, step, arm, "omitted"]
                both, exact = f["order_both"], f["exact"]
                require(f["total"] == 1728 and b["total"] == 576 and 0 <= both <= exact <= 1728
                        and 0 <= f["key_both"] <= exact and 0 <= b["retained"] <= b["strict"] <= 576,
                        "Invalid pair or retention count")
                label(130, base, arm.title())
                for count, color in ((1728, "#e7e9e4"), (exact, "#e8a14c"), (both, "#006b65")):
                    svg.append(f'<rect x="255" y="{base-13}" width="{330*count/1728:.3f}" '
                               f'height="14" fill="{color}"/>')
                label(750, base, f"{both:,} / {exact:,}", align="end")
                label(884, base, f'{f["key_both"]:,}', align="end")
                label(1090, base, f'{b["strict"]} / {b["retained"]}', align="end")
    label(30, height-58, "Key pairs require both answers correct after changing the requested key.", 15)
    label(30, height-28, "BA has 576 groups. Strict requires all six views. Retained also requires success 12,288 updates earlier.", 15)
    return "\n".join(svg+["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", type=int, choices=REPORTS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    payload = render(blocks(args.end), args.end).encode("ascii")
    if args.check:
        require(args.output.read_bytes() == payload, "Different row-order chart")
    else:
        with args.output.open("xb") as stream:
            stream.write(payload)


if __name__ == "__main__":
    main()
