"""Validate and render the complete matched selector study. No model dependencies."""

import argparse
from csv import writer
from html import escape
from io import StringIO
import json
import math
from pathlib import Path
import re

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.key_choice import VIEWS

SEEDS = (8212, 8213, 8214)
LAYOUTS = ("flat", "aligned")
ARMS = ("action", "always", "fade", "shuffled")
STEPS = (0, 96, 192, 384, 768, 1536, 3072, 4608, 6144, 6528, 7680, 9216, 12288,
         18432, 24576, 36864, 49152)
ENDS = (12288, 49152)
PANELS = ("practice", "validation", "fresh")
TITLE = dict(flat="Flat", aligned="Aligned", action="Action only", always="Always",
             fade="Fade", shuffled="Shuffled")


def tag(seed, layout, arm):
    return f"{seed}-{layout}-{arm}"


def keys(d, names):
    need(type(d) is dict and set(d) == set(names), "Unexpected or missing fields")


def pin(s):
    need(type(s) is str and re.fullmatch("[a-f0-9]{64}", s), "Bad fingerprint")


def count(n, bound):
    need(type(n) is int and 0 <= n <= bound, "Count out of range")


def seconds(t):
    need(type(t) in (float, int) and math.isfinite(t) and t >= 0, "Bad duration")


def check_panel(row, panel, prev=None):
    practice = panel == "practice"
    views, n = (("base",), 1536) if practice else (VIEWS, 384)
    size = n * len(views)
    fields = ["answers", "strict", "per_episode", "by_view", "both", "helper",
              "action_loss", "requests"]
    keys(row, fields if prev is None else fields + ["change"])
    keys(row["by_view"], views)
    keys(row["both"], views[1:])
    need(row["requests"] == size, "Wrong denominator")
    seconds(row["action_loss"])
    for k in ("helper", "answers"):
        count(row[k], size)
    count(row["strict"], n)
    episodes = row["per_episode"]
    need(type(episodes) is list and len(episodes) == n // 96, "Missing episodes")
    for v in episodes:
        count(v, 96)
    need(sum(episodes) == row["strict"] and sum(row["by_view"].values()) == row["answers"],
         "Bad view totals")
    base = row["by_view"]["base"]
    count(base, n)
    need(row["strict"] <= base and row["strict"] >= row["answers"] - n*(len(views)-1),
         "Impossible strict total")
    for view, both in row["both"].items():
        other = row["by_view"][view]
        count(other, n)
        count(both, min(base, other))
        need(both >= max(row["strict"], base + other - n), "Impossible paired control")
    if prev is None:
        return
    c = row["change"]
    keys(c, ("retained", "lost", "gained", "neither", "per_episode"))
    for k in ("retained", "lost", "gained", "neither"):
        count(c[k], n)
    need(prev["strict"] == c["retained"] + c["lost"]
         and row["strict"] == c["retained"] + c["gained"]
         and c["neither"] + row["strict"] + c["lost"] == n, "Retention mismatch")
    for a, b, v in zip(prev["per_episode"], episodes, c["per_episode"], strict=True):
        count(v, min(a, b))
        need(v >= a+b-96, "Impossible episode overlap")
    need(sum(c["per_episode"]) == c["retained"], "Inconsistent episode retention")


def validate(data):
    expected = [tag(s, m, a) for s in SEEDS for m in LAYOUTS for a in ARMS]
    keys(data, expected)
    reference = None
    for s in SEEDS:
        for layout in LAYOUTS:
            shared = {}
            for arm in ARMS:
                row = data[tag(s, layout, arm)]
                keys(row, ("settings", "points", "interval_seconds"))
                cfg = row["settings"]
                keys(cfg, ("protocol", "parameters", "batch", "reader", "layout", "arm", "seed",
                           "panels", "torch"))
                need((cfg["protocol"], cfg["parameters"], cfg["batch"], cfg["reader"],
                      cfg["layout"], cfg["seed"], cfg["arm"]) ==
                     ("sss.key-selection.v1", 2377, 16, "symbolic", layout, s, arm), "Wrong trial")
                keys(cfg["panels"], PANELS)
                for p in cfg["panels"].values():
                    pin(p)
                need(re.fullmatch(r"\d+\.\d+\.\d+(?:\+[a-z0-9]+)?", cfg["torch"]), "Bad version")
                identity = (cfg["panels"], cfg["torch"])
                if reference is None:
                    reference = identity
                need(identity == reference, "Unmatched panels or training builds")
                keys(row["points"], map(str, STEPS))
                keys(row["interval_seconds"], map(str, ENDS))
                prior = {}
                for step in STEPS:
                    point = row["points"][str(step)]
                    fields = ["model", "panels", "seconds"]
                    keys(point, fields + ["ablations"] if step in ENDS else fields)
                    pin(point["model"])
                    if not step or (step <= 3072 and arm in ("fade", "always")):
                        need(shared.setdefault(step, point["model"]) == point["model"],
                             "Different start or different training before fade")
                    keys(point["seconds"], ("train", "save_and_restore", "eval"))
                    for v in point["seconds"].values():
                        seconds(v)
                    keys(point["panels"], PANELS)
                    for name in PANELS:
                        current = point["panels"][name]
                        check_panel(current, name, prior.get(name))
                        prior[name] = current
                    if step in ENDS:
                        keys(point["ablations"], ("denied", "shifted"))
                        for sub in point["ablations"].values():
                            check_panel(sub, "fresh")
                        denial = point["ablations"]["denied"]
                        need(denial["answers"] == 1536 and denial["both"]["switch"] == 0,
                             "Key denial failure")
                for endpoint, steps in zip(ENDS, (STEPS[:13], STEPS[13:]), strict=True):
                    duration = row["interval_seconds"][str(endpoint)]
                    seconds(duration)
                    inside = sum(sum(row["points"][str(k)]["seconds"].values()) for k in steps)
                    need(duration >= inside, "Phase durations exceed total")
    return data


def collect(directory):
    out = {}
    for s in SEEDS:
        for layout in LAYOUTS:
            for arm in ARMS:
                name = tag(s, layout, arm)
                parts = []
                for end in ENDS:
                    path = directory / f"pilot-{name}-{end}" / "aggregate.json"
                    data = json.loads(path.read_bytes())
                    keys(data, ("settings", "points", "initial", "seconds"))
                    parts.append(data)
                a, b = parts
                keys(a["points"], map(str, STEPS[:13]))
                keys(b["points"], map(str, STEPS[13:]))
                need(a["settings"] == b["settings"] and a["points"]["0"]["model"] == a["initial"]
                     and a["points"]["12288"]["model"] == b["initial"], "Broken continuation")
                out[name] = dict(settings=a["settings"], points={**a["points"], **b["points"]},
                                 interval_seconds=dict(zip(map(str, ENDS), [a["seconds"], b["seconds"]])))
    return validate(out)


def panel(data, s, layout, arm, step, split="fresh"):
    return data[tag(s, layout, arm)]["points"][str(step)]["panels"][split]


def line_data(data):
    buf = StringIO()
    w = writer(buf, lineterminator="\n")
    w.writerow(["seed", "layout", "arm", "step", "split", "requests", "answers", "row_correct",
                "action_loss", "strict", "retained", "gained", "lost", "both_switch", "both_stay",
                "both_order", "both_rename"])
    for s in SEEDS:
        for layout in LAYOUTS:
            for arm in ARMS:
                for step in STEPS:
                    for split in PANELS:
                        r = panel(data, s, layout, arm, step, split)
                        w.writerow([s, layout, arm, step, split, r["requests"], r["answers"], r["helper"],
                                    r["action_loss"], r["strict"],
                                    *(r.get("change", {}).get(k) for k in ("retained", "gained", "lost")),
                                    *(r["both"].get(k) for k in ("switch", "stay", "order", "rename"))])
    return buf.getvalue()


def table(data):
    lines = [
        "# What lasted after training continued?",
        "",
        "[Read the experiment](README.md) · [Every reading](readings.csv) · [Counts](counts.json)",
        "",
        "All results here use symbolic reads. Each selector had 2,377 parameters. "
        "Strict success requires all eight paths on one ordered anchor. The fresh development "
        "panel contains 384 anchors in four episodes. Several views recur across anchors.",
        "",
        "## Same fresh anchors at two readings",
        "",
        "The first retention column intersects 9,216 with 12,288. The second intersects "
        "36,864 with 49,152. A gain or loss is relative to the earlier reading of the "
        "second pair. A dash in the first-perfect column means no recorded perfect reading.",
        "",
        "| Seed | Layout | Help | First 384 | Kept at 12,288 | Kept at 49,152 | Gained | Lost | Last |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    rows = []
    for s in SEEDS:
        for layout in LAYOUTS:
            for arm in ARMS:
                rows.append((s, layout, arm))
                first = next((f"{n:,}" for n in STEPS if panel(data, s, layout, arm, n)["strict"] == 384), "–")
                mid, end = [panel(data, s, layout, arm, n) for n in ENDS]
                a, b = mid["change"], end["change"]
                lines.append(f"| {s} | {TITLE[layout]} | {TITLE[arm]} | {first} | {a['retained']} | "
                             f"{b['retained']} | {b['gained']} | {b['lost']} | {end['strict']} |")
    lines.extend((
        "", "## Final intervention checks", "",
        "Both columns for the fact edits require a correct base and edited path. The last two "
        "columns change only what the selector sees. Denied gives 1,536 correct answers out "
        "of 3,072 and zero switch pairs for every model. Counts below are all out of 384.",
        "",
        "| Seed | Layout | Help | Both switch | Both stay | Both rename | Strict denied | Strict shifted |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ))
    for s, m, a in rows:
        pt = data[tag(s, m, a)]["points"][str(ENDS[-1])]
        v, q = pt["panels"]["fresh"]["both"], pt["ablations"]
        lines.append(f"| {s} | {TITLE[m]} | {TITLE[a]} | {v['switch']} | {v['stay']} | {v['rename']} | "
                     f"{q['denied']['strict']} | {q['shifted']['strict']} |")
    lines.extend((
        "", "## Cost per run", "",
        "Every row covers 49,152 optimizer updates, 786,432 practice presentations and 17 saved readings. "
        "Total interval time includes optimization, measurement, saves and immediate restore checks. "
        "It excludes shared setup, separate testing and archival. Hardware throughput and live reader "
        "latency require separate measurements. The flat and aligned layouts take different amounts "
        "of arithmetic per example.", "",
        "| Seed | Layout | Help | Train s | Evaluate s | Save and restore s | Intervals s |",
        "|---|---|---|---:|---:|---:|---:|",
    ))
    for s, m, a in rows:
        record = data[tag(s, m, a)]
        totals = [sum(pt["seconds"][k] for pt in record["points"].values())
                  for k in ("train", "eval", "save_and_restore")]
        elapsed = sum(record["interval_seconds"].values())
        lines.append(f"| {s} | {TITLE[m]} | {TITLE[a]} | "
                     + " | ".join(f"{x:.2f}" for x in [*totals, elapsed]) + " |")
    return "\n".join(lines) + "\n"


def chart(data, metric):
    """One panel per layout and training seed. Tied marks share the same coordinates."""
    titles = dict(strict="All eight paths correct", switch="Both sides of a switch correct",
                  answers="Individual answers correct", helper="Displayed row predicted correctly")
    total = 384 if metric in ("strict", "switch") else 3072
    colors = ["#234c98", "#c24e14", "#007864", "#814cb9"]
    ink, muted = "#192f46", "#435a71"
    width, height = 1440, 920
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
           f'width="{width}" height="{height}" role="img">',
           f'<title>{titles[metric]} on the fresh development panel</title>',
           '<desc>Two rows of three learning curves. Each panel shows four supervision schedules '
           'for one seed. Lines connect measured checkpoints. The CSV gives exact values.</desc>',
           '<rect width="100%" height="100%" fill="#f4f7fa"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=15, fill=muted, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def line(x, y, xx, yy, color, stroke=1, dash="none"):
        svg.append(f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="{color}" '
                   f'stroke-width="{stroke}" stroke-dasharray="{dash}"/>')

    text(38, 45, "SSS    /    RETURNED KEYS    /    SYMBOLIC READER", 16, "#15634e", 700)
    text(38, 94, titles[metric], 37, ink, 700)
    text(38, 130, f"Fresh development panel   ·   {total:,} possible per reading   ·   "
         "2,377 trainable parameters per selector", 20)
    marks = ("none", "10 5", "5 3", "2 4")
    for j, arm in enumerate(ARMS):
        x = 40 + 240*j
        line(x, 171, x+45, 171, colors[j], 4, marks[j])
        text(x+57, 177, TITLE[arm], 18, ink, 700)
    line(1035, 171, 1073, 171, "#617383", 2, "6 5")
    text(1086, 177, "Fade reaches zero", 18, ink)
    for i, layout in enumerate(LAYOUTS):
        for j, seed in enumerate(SEEDS):
            left, top = 32 + 462*j, 205 + 306*i
            x0, y0 = left+66, top+245
            svg.append(f'<rect x="{left}" y="{top}" width="449" height="292" rx="10" '
                       'fill="#ffffff" stroke="#d5dfe9"/>')
            text(left+21, top+33, TITLE[layout], 21, ink, 700)
            text(left+427, top+32, f"Seed {seed}", 16, muted, 400, "end")

            def x(step):
                return x0 + STEPS.index(step)*22

            def y(value):
                return round(y0 - 186*value/total, 2)

            for v in range(0, total+1, total//4):
                line(x0, y(v), x(STEPS[-1]), y(v), "#dbe3ec")
                text(x0-12, y(v)+5, f"{v:,}", 14, muted, 400, "end")
            for step in (0, 384, 3072, 6144, 12288, 49152):
                text(x(step), y0+26, f"{step:,}", 14, muted, 400, "middle")
            line(x(6144), top+50, x(6144), y0+6, "#617383", 1.8, "6 5")
            for a, arm in enumerate(ARMS):
                points = []
                for step in STEPS:
                    r = panel(data, seed, layout, arm, step)
                    v = r["both"]["switch"] if metric == "switch" else r[metric]
                    points.append((x(step), y(v), v))
                pairs = " ".join(f"{xx},{yy}" for xx, yy, _ in points)
                svg.append(f'<polyline points="{pairs}" fill="none" stroke="{colors[a]}" '
                           f'stroke-width="2.8" stroke-linejoin="round" stroke-dasharray="{marks[a]}"/>')
                # Nested rings show ties without shifting the measured coordinates.
                for step, (xx, yy, value) in zip(STEPS, points, strict=True):
                    svg.append(f'<circle cx="{xx}" cy="{yy}" r="{5.5-1.25*a}" stroke="{colors[a]}" '
                               f'fill="none" stroke-width="1.5"><title>{TITLE[arm]} at {step:,} updates, '
                               f'{value:,} of {total:,}</title></circle>')
    text(38, 853, "Optimizer updates   ·   Readings are equally spaced on the chart. "
         "Intervals vary in training time.", 17, ink, 700)
    text(38, 889, "Each ring marks a measured score. Ties overlap. "
         "Fade and Shuffled lose position supervision at 6,144 updates.", 17)
    return "\n".join([*svg, "</g></svg>", ""])


def write(directory, data):
    validate(data)
    directory.mkdir()
    files = {"counts.json": json.dumps(data, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n",
             "readings.csv": line_data(data), "DETAIL.md": table(data)}
    for key in ("strict", "switch", "answers", "helper"):
        files[key + ".svg"] = chart(data, key)
    for name, value in files.items():
        with (directory/name).open("x", encoding="utf8", newline="") as f:
            f.write(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--counts", type=Path)
    source.add_argument("--runs", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    data = collect(args.runs) if args.runs else json.loads(args.counts.read_bytes())
    write(args.out, data)


if __name__ == "__main__":
    main()
