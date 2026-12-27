"""Compare the six episodic readers at the same numbers of training examples."""

import argparse
from pathlib import Path
from xml.sax.saxutils import escape

from .memory_million import GRID, MILESTONES, require, validate
from .memory_plot import COLORS, INK, MODES, SLATE

DATA = Path(__file__).resolve().parents[2]/"docs/residual/episodic-memory"
SOURCES = {"compact": "compact1m.csv", "sql": "sql1m.csv", "packet": "json1m.csv"}
READERS = {"packet": "Packet", "sequence": "Sequence"}
FREE = ("fresh_live", "wording_live", "aliases_live", "new_ops_live", "combined_live")
DECISIONS = ("ops_first", "ops_all_calls", "ops_given_results", "new_ops_answers", "new_ops_live")


def compare(texts, prefix):
    """Check the identity, shared prefix, coverage and costs of each pair."""
    require(texts.keys() == SOURCES.keys(), "Need exactly one pair per command format")
    rows = {}
    for mode in SOURCES:
        pair = validate(texts[mode], prefix)
        for reader in READERS:
            series = [pair[reader, step] for step in GRID]
            for i, row in enumerate(series):
                require(row["format"] == mode, "Swapped command format")
                if i:
                    last = series[i-1]
                    for key in ("positions", "tokens", "labels"):
                        require(int(row[key]) > int(last[key]), "Missing training exposure")
                if int(row["step"]) in MILESTONES:
                    require(int(row["new_ops_live"]) <= int(row["new_ops_answers"]) <= 32,
                            "Impossible path or answer count")
            rows[mode, reader] = {int(row["step"]): row for row in series}
    return rows


def load(folder=DATA):
    return compare({k: (folder/v).read_text() for k, v in SOURCES.items()},
                   (folder/"through100k.csv").read_text())


def summaries(rows):
    """Build both result tables from the named columns, including the regression checks."""
    def table(header, body, labels=2):
        align = ["---"]*labels+["---:"]*(len(header)-labels)
        return "\n".join("| "+" | ".join(map(str, line))+" |" for line in (header, align, *body))

    familiar, transfers = [], []
    for command in SOURCES:
        for reader in READERS:
            s = rows[command, reader]
            r = s[125000]
            name = MODES[command], READERS[reader]
            first = next((f"{k:,}" for k in GRID if s[k]["fresh"] == "128"), "None")
            lowest = min(int(s[k]["fresh"]) for k in GRID if k >= 12500)
            familiar.append([*name, *(s[k]["fresh_live"] for k in sorted(MILESTONES)),
                             first, lowest, r["hidden"]])
            transfers.append([*name, *(r[k] for k in DECISIONS), r["new_ops_invalid"],
                              r["new_ops_premature"], r["new_ops_calls"]])
    costs = []
    for mode in SOURCES:
        pair = [rows[mode, reader][125000] for reader in READERS]
        costs.append([MODES[mode], *(format(int(pair[0][k]), ",") for k in ("tokens", "labels", "positions")),
                      *(format(float(record["train_s"]), ".1f") for record in pair)])
    return (
        table(["Commands", "Reader", "10k", "100k", "1M", "First 128 at update",
               "Later low", "Hidden"], familiar),
        table(["Commands", "Reader", "First call", "All calls", "Given results", "Answer",
               "Path", "Invalid", "Early", "Queries"], transfers),
        table(["Commands", "Input and output tokens", "Supervised labels", "Padded positions",
               "Packet training seconds", "Sequence training seconds"], costs, 1),
    )


def render(rows):
    """Give counts and denominators for every bar and both evaluation settings."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1190" height="890" '
           'viewBox="0 0 1190 890" role="img">',
           '<title>Six readers at 100,000 and one million memory examples</title>',
           '<desc>Free interaction on five panels. The lower chart separates reference prompts '
           'from independent generation on the 32 new combinations.</desc>',
           '<rect width="1190" height="890" fill="#fafcfd"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, s, size=16, color=INK, bold=False, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{700 if bold else 400}" fill="{color}">{escape(str(s))}</text>')

    def rect(x, y, w, h, fill):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}"/>')

    text(32, 44, "Which memory skills transfer?", 29, bold=True)
    text(32, 76, "Complete paths through stop, generated freely. Each cell shows 100,000 → 1,000,000 examples.", 18)
    text(32, 103, "A bar shows the final share of correct requests. Counts compare readers within each command format.", 15, SLATE)
    text(32, 471, "Where does a new combination fail?", 25, bold=True)
    text(32, 501, "Same 32 requests at one million examples. The first three scores use verified prefixes. The last two run freely.", 16)
    for section, (baseline, fields, titles) in enumerate([
        (152, FREE, ("Familiar /128", "Reworded /128", "Aliases /128", "Combinations /32", "All changes /32")),
        (554, DECISIONS, ("First call", "All calls", "Answer given data", "Free answer", "Free path")),
    ]):
        text(32, baseline, "Commands", 16, bold=True)
        text(174, baseline, "Reader", 16, bold=True)
        for j, name in enumerate(titles):
            text(368+178*j, baseline, name, 16, INK, True, "middle")
        if section:
            rect(280, baseline-39, 526, 4, "#7992a6")
            rect(814, baseline-39, 348, 4, "#b67727")
        for i, (mode, reader) in enumerate((m, a) for m in SOURCES for a in READERS):
            y = baseline+38+42*i
            color = COLORS[reader]
            if i % 2 == 0:
                rect(20, y-25, 1150, 41, "#eaf1f5")
                text(32, y, MODES[mode], 16, bold=True)
            text(174, y, READERS[reader], 16, color, True)
            for j, key in enumerate(fields):
                x = 368+178*j
                total = 32 if section or j >= 3 else 128
                series = rows[mode, reader]
                before, after = [int(series[t][key]) for t in (12500, 125000)]
                value = str(after) if section else f"{before} → {after}"
                text(x, y-3, value, 16, INK, True, "middle")
                rect(x-66, y+4, 132, 5, "#d1dfe6")
                if after:
                    rect(x-66, y+4, round(132*after/total, 2), 5, color)
    text(32, 846, "The third column gives the reader the correct calls and observations. A free answer can be right after a wrong call.", 15)
    text(32, 871, "One seed per reader and format. Training examples match across rows. Command lengths and compute costs differ.", 15, SLATE)
    return "\n".join([*out, "</g></svg>"])+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare the stored chart byte for byte")
    args = parser.parse_args()
    rows = load()
    chart = render(rows)
    if args.check:
        require(chart == (DATA/"six1m.svg").read_text(), "Outdated comparison")
        report = (DATA/"MILLION.md").read_text()
        for block in summaries(rows):
            require(report.count(block) == 1, "Outdated comparison table")
    else:
        print(chart, end="")


if __name__ == "__main__":
    main()
