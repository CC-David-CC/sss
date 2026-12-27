"""Draw stopped originals for the full registered practice-order grid."""

import argparse
from pathlib import Path

from .reader_substeps_order_grid import COMMON, ENDS, SEEDS, grid, histories, locations, require

# Keep the shared 7612/7612 row only once. Group rotations by field parent.
PARENTS = tuple((s, COMMON) for s in SEEDS) + tuple((s, s) for s in SEEDS[1:])
COLUMNS = (("Practice", 2304, "#326198"), ("Fresh", 1728, "#006a63"),
           ("Both rows", 1728, "#815b96"), ("BA", 576, "#a64727"))


def counts(block):
    row = block["rows"][-1]
    a, b = [row["scores"][k]["native"]["cells"] for k in ("practice", "fresh")]
    plain = [item["familiar"] for item in (a, b)]
    result = [c["stages"][-1]["exact"] for c in plain]
    result.extend((locations(plain[1], "native")["both"], b["omitted"]["stages"][-1]["exact"]))
    for cell, value, (_, n, _) in zip([*plain, plain[1], b["omitted"]], result, COLUMNS, strict=True):
        require(cell["membership"]["n"] == n and type(value) is int and 0 <= value <= n,
                "Wrong rotation denominator")
    return result


def draw(runs, end):
    require(tuple(runs) == grid() and end in ENDS, "Incomplete rotation grid")
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="890" viewBox="0 0 1280 890" '
           'role="img" aria-labelledby="title desc">',
           f'<title id="title">Practice order and fresh answers at {end:,} updates</title>',
           '<desc id="desc">Three rotations per field checkpoint. Bars give the fraction of the '
           'panel correct. Row location and final answer are separate measurements.</desc>',
           '<rect width="1280" height="890" fill="#fbfaf6"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#203348">']

    def label(x, y, text, size=15, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{text}</text>')

    label(32, 44, f"Does changing practice order change fresh answers at {end:,} updates?", 26, 700)
    label(32, 77, "Each block starts from the same field checkpoint. The shift changes when batches arrive, "
          "keeping exposure fixed.", 16)
    for x, title in ((34, "Init"), (106, "Stream"), (204, "Shift"), (1150, "Fresh Δ")):
        label(x, 126, title, 16, 700)
    for col, (name, n, _) in enumerate(COLUMNS):
        label(294+col*210, 126, f"{name} / {n:,}", 16, 700)
    for group, (init, stream) in enumerate(PARENTS):
        top = 146+group*126
        color = "#e9f1f1" if stream == COMMON else "#f1eee7"
        svg.append(f'<rect x="20" y="{top}" width="1240" height="116" rx="7" fill="{color}"/>')
        for x, value in ((34, init), (106, stream)):
            label(x, top+64, value, 16, 700)
        for phase, shift in enumerate(("0", "1/3", "2/3")):
            y = top+27+phase*36
            arm = runs[init, stream, phase]
            require(tuple(b["rows"][-1]["step"] for b in arm) == ENDS[:ENDS.index(end)+1],
                    "Wrong endpoint")
            values = counts(arm[-1])
            label(204, y, shift)
            if phase == 0:
                baseline = values[1]
            label(1220, y, f"{values[1]-baseline:+,}" if phase else "ref", 15, 700, "end")
            for col, ((_, n, fill), value) in enumerate(zip(COLUMNS, values, strict=True)):
                x = 294+col*210
                svg.append(f'<rect x="{x}" y="{y-13}" width="120" height="13" fill="#d6dddf"/>')
                svg.append(f'<rect x="{x}" y="{y-13}" width="{120*value/n:.3f}" height="13" fill="{fill}"/>')
                label(x+182, y, f"{value:,}", 15, 400, "end")
    label(32, 808, "Practice and fresh count correct values with a stop on AA, AB and BB. "
          "Both rows counts correct locations on those fresh requests.")
    label(32, 836, "BA counts fresh answers on the omitted order. Fresh Δ compares each shift with "
          "zero on the same parent. The bars start at zero.")
    label(32, 864, "The first three blocks share the same practice stream. "
          "Each phase uses the indicated fraction of a window as a left shift.")
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end", type=int, choices=ENDS)
    p.add_argument("path", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    contents = draw(histories(args.end)[0], args.end)
    if args.write:
        with args.path.open("x", encoding="utf-8") as f:
            f.write(contents)
    require(contents.encode() == args.path.read_bytes(), "Stale rotation chart")
