"""Plot the wording study from the public counts, without a model or private outputs."""

import argparse
import csv
from html import escape
from itertools import product
from pathlib import Path
import sys

from .field_wording_report import FREE, ORDER, PANELS, PARTS, ROLES, TABLES, contrasts, require

DATA = Path(__file__).resolve().parents[2] / "docs/residual/episodic-memory"
STAGES = (
    ("First command", "Free generation. Count a history only if the first request is correct in all eight sessions."),
    ("Second command given the reference observation",
     "A separate diagnostic on four requests per history. It bypasses the first decision."),
    ("Complete interaction", "Both requests, the final answer and the stop must pass in all eight sessions."),
)
READERS = tuple((r, a) for r in ("packet", "sequence") for a in ("together", "apart", "ordinary"))

HEADERS = {
    "panels": ("reader", "arm", "prompt", "metric", "histories", "original", "edited",
               "both", "lost", "gained", "neither"),
    "changes": ("reader", "arm", "start", "end", "group_size", "metric", "histories",
                "both", "lost", "gained", "neither"),
    "isolated": ("reader", "arm", "prompt", "decision", "histories", "requests",
                 *PARTS, *(k + "_items" for k in PARTS)),
}


def index(samples, keys, order):
    found = {}
    for row in samples:
        key = tuple(row[k] for k in keys)
        require(key not in found, "Duplicate reading")
        require(None not in row and None not in row.values(), "Ragged row")
        values = {k: int(v) for k, v in row.items() if k not in keys}
        require(values["histories"] == 32, "Wrong number of histories")
        for name, v in values.items():
            items = name.endswith("_items") or name == "requests"
            require(0 <= v <= (128 if items else 32), "Count out of bounds")
        found[key] = values
    require(list(found) == list(order), "Wrong coverage or order")
    return found


def load(root):
    tables = {}
    for name in TABLES:
        with (root / f"wording-{name}.csv").open(encoding="ascii", newline="") as stream:
            rows = csv.DictReader(stream)
            require(tuple(rows.fieldnames or ()) == HEADERS[name], "Changed columns")
            tables[name] = list(rows)
    who = ("reader", "arm")
    panels = index(tables["panels"], (*who, "prompt", "metric"),
                   ((*r, p, k) for r, p, k in product(ORDER, PANELS, FREE)))
    parts = index(tables["isolated"], (*who, "prompt", "decision"),
                  ((*r, p, d) for r, p, d in product(ORDER, PANELS, ROLES)))
    changes = index(tables["changes"], (*who, "start", "end", "group_size", "metric"),
                    ((*r, a, b, n, k) for r, (a, b), n, k in product(ORDER, contrasts(), ("4", "8"), FREE)))

    def joint(r, a, b):
        require(r["lost"] + r["both"] == a and r["gained"] + r["both"] == b and
                r["neither"] == 32 - a - r["gained"], "Joint counts disagree")

    for (reader, arm, prompt, metric), v in panels.items():
        joint(v, v["original"], v["edited"])
        if metric == "first":
            require(v["lost"] == v["gained"] == 0, "First command changed with unseen values")
    for (reader, arm, a, b, size, metric), v in changes.items():
        col = "both" if size == "8" else "original"
        x, y = (panels[reader, arm, p, metric] for p in (a, b))
        joint(v, x[col], y[col])
        if size == "8":
            base = changes[reader, arm, a, b, "4", metric]["both"]
            require(base - x["lost"] - y["lost"] <= v["both"] <= base, "Impossible paired loss")

    cells = {}
    for r, p in product(READERS, PANELS):
        calls = {k: panels[(*r, p, k)] for k in FREE}
        for column in ("original", "edited", "both"):
            require(calls["exact"][column] <= calls["calls"][column] <= calls["first"][column]
                    and calls["exact"][column] <= calls["correct"][column]
                    and calls["calls"][column] + calls["correct"][column] <= 32 + calls["exact"][column], "Impossible trajectory")
        given = parts[(*r, p, "given")]
        for role in ROLES:
            z = parts[(*r, p, role)]
            require(z["requests"] == 128, "Incomplete requests")
            for name in PARTS:
                require(4 * z[name] <= z[name + "_items"] <= 96 + z[name], "Invalid grouping")
            for suffix, n in (("", 32), ("_items", 128)):
                a, b = z["identifier" + suffix], z["parsed_field" + suffix]
                require(a + b - n <= z["call" + suffix] <= min(a, b, z["field_token" + suffix]),
                        "Call without required fields")
        require(parts[(*r, p, "hidden_id")]["identifier"] == 0 and
                parts[(*r, p, "hidden_field")]["field_token"] == 0, "Negative control")
        require(parts[(*r, p, "hidden_id")]["identifier_items"] <= 64 and
                parts[(*r, p, "hidden_field")]["field_token_items"] <= 64, "Paired hidden requests")
        cells[r, p] = calls["first"]["both"], given["call"], calls["exact"]["both"]
    return cells


def render(cells):
    art = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="1030" viewBox="0 0 1040 1030" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Two-step memory questions under changed wording</title>',
        '<desc id="desc">Each cell shows the count out of 32 histories that passed every request. '
        'The middle panel supplies the correct first result. Six runs share seed 7701.</desc>',
        '<rect width="1040" height="1030" fill="#fafbf9"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#142f3d">',
    ]

    def text(x, y, msg, size=14, side="start", bold=False, ink="#142f3d"):
        weight = 700 if bold else 400
        art.append(f'<text x="{x}" y="{y}" text-anchor="{side}" font-weight="{weight}" '
                   f'font-size="{size}" fill="{ink}">{escape(msg)}</text>')

    def color(n):
        return ("#e7edef" if n == 0 else "#b9ded6" if n <= 8 else "#7ec2b2" if n <= 16 else
                "#207d72" if n <= 24 else "#00594f")

    def tile(x, y, n):
        art.append(f'<rect x="{x}" y="{y}" width="68" height="23" rx="3" fill="{color(n)}"/>')
        text(x + 34, y + 16, str(n), 14, "middle", True, "white" if n > 16 else "#142f3d")

    text(26, 40, "Can the reader follow a reworded request?", 28, bold=True)
    text(27, 69, "Histories solved out of 32   ·   Frozen readers   ·   Seed 7701", 16)
    for i, value in enumerate((0, 8, 16, 24, 32)):
        tile(640 + i * 74, 47, value)
    for stage, (heading, caption) in enumerate(STAGES):
        start = 110 + stage * 297
        text(27, start, heading, 19, bold=True)
        text(27, start + 23, caption)
        for j, name in enumerate(("Read", "Show", "Follow", "New")):
            text((342, 572, 802, 962)[j], start + 52, name, 15, "middle", True)
        for i, prompt in enumerate(PANELS):
            x = 234 + 74 * i + (i // 3) * 8 + (4 if i == 9 else 0)
            label = "Schema" if prompt == "schema" else prompt.split("_")[1].title()
            text(x + 34, start + 72, label, 13, "middle")
            for j, arm in enumerate(READERS):
                y = start + 81 + j * 26 + (6 if j >= 3 else 0)
                if i == 0:
                    if j in (0, 3):
                        text(26, y + 16, arm[0].title(), 14, bold=True)
                    text(127, y + 16, arm[1].title())
                tile(x, y, cells[arm, prompt][stage])
        art.append(f'<path d="M26 {start + 257}h976" stroke="#bdcfd0"/>')
    text(26, 996, "Moved keeps the same words. Short changes both the wording and the length.", 14)
    text(26, 1017, "New Schema uses the standard Read question with different schema terms. The panels reuse the same 32 histories.", 14)
    return ("\n".join(art + ["</g>", "</svg>"]) + "\n").encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DATA)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    svg = render(load(args.source))
    if args.check is None:
        sys.stdout.buffer.write(svg)
    else:
        require(svg == args.check.read_bytes(), "Plot differs from counts")


if __name__ == "__main__":
    main()
