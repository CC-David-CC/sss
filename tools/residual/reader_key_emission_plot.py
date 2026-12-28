"""Compare the original single-call outcomes immediately before and after each switch."""

import argparse
import csv
from io import StringIO
from xml.sax.saxutils import escape

from sss.suites.ascii_school.learned.ledger import stable
from .reader_key_emission import FORKS, ROOT, SEEDS, STRIDE, partition, require

PIN = "39da2beaffaabe3e4e1eb67b2117277b7dda4f1880557d063b185a8ebeb07039"
COLORS = ("#08665f", "#547fa7", "#ca6b2b")
INK = "#142d41"
GRAY = "#435b69"


def selected(table):
    cells = {}
    for r in csv.DictReader(StringIO(table)):
        fork, step, seed, prompt = (int(r[k]) for k in ("fork", "step", "seed", "prompt"))
        if r["panel"] != "fresh" or step not in (fork, fork+STRIDE):
            continue
        key = fork, seed, step-fork, prompt
        require(key not in cells and fork in FORKS and seed in SEEDS and prompt in (26, 30),
                "Wrong cell in switch figure")
        values = partition(*(int(r[k]) for k in ("n", "correct", "legal", "stopped")))
        require(int(r["n"]) == 1152 and values["no_stop"] == 0 and
                all(int(r[k]) == v for k, v in values.items()), "Inconsistent figure category")
        cells[key] = tuple(values.values())[:3]
    require(len(cells) == 24, "Need all seeds at both points in both schedules")
    return cells


def plot(cells):
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 852" role="img" aria-labelledby="title desc">',
        '<title id="title">What did the reader return after two-step practice?</title>',
        '<desc id="desc">Each row shows 1,152 fresh single calls per prompt, before or 3,072 updates '
        'after a change in practice. Numbers count correct, wrong in range, and outside the range. '
        'All calls stopped. A table accompanies this figure.</desc>',
        '<rect width="1080" height="852" fill="#fafbf9"/>',
        '<g font-family="DejaVu Sans, sans-serif">',
    ]

    def text(x, y, s, size=14, color=INK, weight=400, end=False):
        anchor = "end" if end else "start"
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}"'
                     f' text-anchor="{anchor}">{escape(s)}</text>')

    def line(y):
        lines.append(f'<path d="M24 {y}H1056" fill="none" stroke="#ccdbdb"/>')

    text(24, 41, "What did the reader return after two-step practice?", 28, weight=700)
    text(24, 72, "Single calls on the same 48 fresh tables. All 1,152 requests per bar ended with a stop.", 17, GRAY)
    for i, (x, name) in enumerate(((24, "Correct"), (200, "Wrong symbol in range"), (482, "Outside the requested range"))):
        lines.append(f'<rect x="{x}" y="96" width="15" height="15" fill="{COLORS[i]}"/>')
        text(x+24, 109, name, 15, weight=600)
    for x, title in ((206, "Return the next key"), (646, "Return the stored value")):
        text(x, 156, title, 18, weight=700)
        for j, title in enumerate(("Right", "Wrong", "Outside")):
            text(x+247+79*j, 182, title, 13, GRAY, end=True)
    text(24, 182, "Seed", 13, GRAY)
    text(90, 182, "Updates", 13, GRAY)
    line(194)
    for i, fork in enumerate(FORKS):
        y0 = 225+296*i
        text(24, y0, f"Switch at {fork:,} total updates", 17, weight=700)
        for j, seed in enumerate(SEEDS):
            for extra in (0, STRIDE):
                y = y0+31+79*j+31*(extra > 0)
                if not extra:
                    text(24, y, str(seed), 15, weight=700)
                text(90, y, "Before" if not extra else f"+{extra:,}", color=GRAY)
                for x, prompt in ((206, 30), (646, 26)):
                    offset = 0
                    for k, count in enumerate(cells[fork, seed, extra, prompt]):
                        begin, width = x+offset/6, count/6
                        lines.append(f'<rect x="{begin:.3f}" y="{y-13}" width="{width:.3f}" '
                                     f'height="15" fill="{COLORS[k]}"/>')
                        text(x+247+79*k, y, f"{count:,}", 14, weight=600 if count else 400, end=True)
                        offset += count
                    require(offset == 1152, "Incomplete bar")
            line(y0+79*(j+1))
    text(24, 804, "The +3,072 row is the first check after training switched to two-step answers.", 15, GRAY)
    text(24, 831, "The key prompt and the value prompt ask for different encodings of the same record.", 15, GRAY)
    return "\n".join([*lines, "</g>", "</svg>", ""])


def figure():
    return plot(selected(stable(ROOT/"key-emission.csv", PIN).decode("ascii")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        require((ROOT/"key-emission.svg").read_bytes() == figure().encode("utf8"), "Changed chart")
    else:
        print(figure(), end="")
