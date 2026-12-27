"""Plot independently generated paths and their paired retention for the two-field study."""

import argparse
import csv
import math
from pathlib import Path
from xml.sax.saxutils import escape

from .field_report import DATA, DETAIL, FULL, LIVE, N, ORDER, STEPS, overlap, require

INK, SUB, LINE = "#142e40", "#456072", "#d5e2e9"
PREFIX, SOLO, HELD = "#996021", "#006588", "#006550"
DISPLAY = {("packet", "together"): 0, ("packet", "apart"): 1, ("packet", "ordinary"): 2,
           ("sequence", "together"): 3, ("sequence", "apart"): 4, ("sequence", "ordinary"): 5}


def number(item):
    text = str(item)
    require(text.isascii() and text.isdecimal() and str(int(text)) == text and 0 <= int(text) <= N,
            "Expected a count of histories")
    return int(text)


def panels(tables):
    """Use the recorded paired count. Equal totals alone cannot identify the same histories."""
    curve, live, changed = (tables[k] for k in ("curve", "live", "transfer"))
    n, remainder = divmod(len(curve), len(STEPS))
    require(not remainder and 1 <= n <= len(ORDER), "Missing curve readings")
    schedules = ORDER[:n]
    for rows, steps, variants in ((curve, STEPS, (None,)), (live, LIVE, (None,)), (changed, FULL, DETAIL)):
        expected = [(a, b, str(step), variant) for a, b in schedules for step in steps for variant in variants]
        require([(r["reader"], r["schedule"], str(r["update"]), r.get("condition")) for r in rows] == expected,
                "Missing or crossed reports")
    parsed = {}
    for key in schedules:
        def arm(rows):
            return [r for r in rows if (r["reader"], r["schedule"]) == key]

        prefix = {int(r["update"]): number(r["prefix_path"]) for r in arm(curve)}
        free = {int(r["update"]): number(r["exact_strict"]) for r in arm(live)}
        transfer = {(int(r["update"]), r["condition"]): number(r["exact_strict"]) for r in arm(changed)}
        for i, row in enumerate(arm(live)):
            if i:
                overlap(number(row["retained"]), free[LIVE[i-1]], free[LIVE[i]])
            else:
                require(row["retained"] in ("", None), "Unexpected earlier observation")
            if i != len(LIVE)-1:
                require(row["kept_both"] in ("", None), "Early primary measure")
        kept = number(arm(live)[-1]["kept_both"])
        overlap(kept, free[6144], free[12288])
        parsed[key] = prefix, free, kept, [transfer[12288, k] for k in DETAIL]
    return parsed


def render(tables):
    result = panels(tables)
    measured = [key for key in DISPLAY if key in result]
    pending = [" ".join(key) for key in DISPLAY if key not in result]
    gap = 14 if len(measured) > 1 else 0
    base = 194 + 97 * len(measured) + gap + 38
    height = base + 122 + 30 * bool(pending)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="{height}" '
           f'viewBox="0 0 1360 {height}" role="img" aria-labelledby="title description">',
           '<title id="title">Requesting the right field on new histories</title>',
           '<desc id="description">Each history must pass text and actor requests with the original and '
           'renamed record numbers. Teal counts complete paths at both primary checkpoints. '
           'Changed values, wording and schema are separate final checks. '
           'Only completed runs have plotted measurements.</desc>',
           f'<rect width="1360" height="{height}" fill="#f6f9fb"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=16, color=INK, bold=False, anchor="start"):
        weight = ' font-weight="bold"' if bold else ''
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}"'
                   f'{weight}>{escape(str(value))}</text>')

    def line(x, y, end, bottom, color=LINE, width=1):
        out.append(f'<path d="M{x} {y} L{end} {bottom}" stroke="{color}" stroke-width="{width}"/>')

    def x(step):
        return round(236 + 491 * math.log1p(step / 8) / math.log1p(12288 / 8), 2)

    text(36, 41, "Can the reader switch from text to actor?", 29, INK, True)
    text(36, 73, "Each point counts complete successes out of 32 new histories. Each history requires four correct paths.", 18, SUB)
    text(1324, 40, f"{len(result)} of 6 runs", 18, HELD, True, "end")
    text(1324, 70, "Seed 7701", 16, SUB, False, "end")
    line(37, 109, 69, 109, PREFIX, 2)
    out.append(f'<rect x="50" y="106" width="6" height="6" fill="{PREFIX}"/>')
    text(80, 115, "Given each preceding token", 16, PREFIX, True)
    line(365, 109, 397, 109, SOLO, 3)
    out.append(f'<circle cx="381" cy="109" r="4" stroke="{SOLO}" stroke-width="2" fill="white"/>')
    text(408, 115, "Generated independently", 16, SOLO, True)
    text(1324, 115, "All scores use development histories", 16, SUB, False, "end")
    text(38, 172, "Reader", 16, INK, True)
    text(236, 151, "Additional training updates", 16, INK, True)
    for step in (0, 32, 128, 512, 1536, 3072, 6144, 12288):
        text(x(step), 179, f"{step:,}", 13, SUB, False, "middle")
    text(897, 151, "Generated independently", 15, SOLO, True, "middle")
    text(1193, 151, "Changed at 12,288", 15, INK, True, "middle")
    columns = (808, 898, 990, 1104, 1194, 1285)
    for xpos, name in zip(columns, ("6,144", "12,288", "Both", "Values", "Wording", "Schema"), strict=True):
        text(xpos, 179, name, 15, HELD if name == "Both" else SUB, name == "Both", "middle")

    for pos, key in enumerate(measured):
        model, arm = key
        top = 194 + 97 * pos + (gap if model == "sequence" else 0)
        out.append(f'<rect x="26" y="{top}" width="1308" height="94" rx="5" fill="white"/>')
        text(40, top+39, model.capitalize(), 18, INK, True)
        text(40, top+65, arm.capitalize(), 16, SUB)
        prefix, free, kept, transfer = result[key]
        out.append(f'<rect x="951" y="{top+6}" width="78" height="82" rx="4" fill="#e1f5ed"/>')
        line(1047, top+10, 1047, top+84)

        def y(v):
            return top+79-2*v

        for k in (0, 16, 32):
            line(x(0), y(k), x(12288), y(k))
            if k != 16:
                text(219, y(k)+4, k, 12, SUB, False, "end")
        for k in (128, 512, 1536, 6144, 12288):
            line(x(k), y(32), x(k), y(0))
        for name, points, color, width in (("prefix", prefix, PREFIX, 1.8), ("free", free, SOLO, 2.4)):
            coords = " ".join(f"{x(k)},{y(v)}" for k, v in points.items())
            out.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-linejoin="round" '
                       f'stroke-width="{width}"/>')
            for k, value in points.items():
                desc = f"{model} {arm} {name}, +{k} updates, {value} of 32"
                if name == "free":
                    out.append(f'<circle cx="{x(k)}" cy="{y(value)}" r="4.5" stroke-width="2.5" stroke="{color}" '
                               f'fill="white"><title>{desc}</title></circle>')
                else:
                    out.append(f'<rect x="{x(k)-3:.2f}" y="{y(value)-3}" width="6" height="6" fill="{color}">'
                               f'<title>{desc}</title></rect>')
        for i, value in enumerate([free[6144], free[12288], kept, *transfer]):
            text(columns[i], top+55, value, 24, HELD if i == 2 else SOLO if i < 2 else INK, i == 2, "middle")
    text(36, base, "Both counts the same histories solved at 6,144 and 12,288. The 9,216 reading is plotted separately.", 17, HELD, True)
    text(36, base+33, "The reader must make both calls, answer and stop for text and actor, before and after renaming the record.", 16, SUB)
    text(36, base+62, "Together puts the pair in one update. Apart separates it by four updates. Ordinary continues the earlier lessons.", 16, SUB)
    text(36, base+91, "The horizontal scale expands early updates. Lines connect measurements. Where curves coincide the circles cover the squares.", 16, SUB)
    if pending:
        text(36, base+121, "Awaiting measurements for " + ", ".join(pending) + ".", 15, SUB)
    out.append("</g></svg>")
    return "\n".join(out)+"\n"


def load(folder):
    result = {}
    for name in ("curve", "live", "transfer"):
        with (folder/f"field-{name}.csv").open(encoding="utf-8", newline="") as f:
            parser = csv.DictReader(f)
            require(parser.fieldnames and len(set(parser.fieldnames)) == len(parser.fieldnames), "Duplicate headers")
            result[name] = list(parser)
            require(all(None not in row and None not in row.values() for row in result[name]), "Malformed CSV")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?", default=DATA)
    p.add_argument("--check", type=Path)
    args = p.parse_args()
    svg = render(load(args.folder))
    if args.check:
        require(args.check.read_bytes() == svg.encode(), "Field chart differs")
    else:
        print(svg, end="")
