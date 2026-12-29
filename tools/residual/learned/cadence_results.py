"""Check a post-hoc replay against the original anchors and rebuild aggregate figures."""

import argparse
import csv
from html import escape
from io import StringIO
import json
import math
from pathlib import Path

from .key_results import ARMS, SEEDS, TITLE, count, keys, need, pin

READINGS = tuple(range(24576, 49153, 96))
ANCHORS = (24576, 36864, 49152)


def validate_head(rows, size, target):
    """An exact tie selects class 0. Positive gaps are always correct."""
    need(type(rows) is list and len(rows) == 4, "Expected four conditions")
    for triple, label in zip(rows, target, strict=True):
        need(type(triple) is list and len(triple) == 3, "Incomplete class scores")
        hits, lo, hi = triple
        count(hits, size)
        need(all(type(x) in (int, float) and math.isfinite(x) for x in (lo, hi)) and lo <= hi,
             "Invalid signed range")
        perfect = lo > 0 or (lo == 0 and label == 0)
        failed = hi < 0 or (hi == 0 and label == 1)
        need((hits == size) == perfect and (hits == 0) == failed, "Inconsistent hits and margins")


def total(x, head):
    return sum(t[0] for t in x[head])


def floor(x, head):
    return min(t[1] for t in x[head])


def validate_read(row, split):
    keys(row, ("action", "row", "strict", "loss", "stay", "switch"))
    practice = split == "practice"
    n = 1536 if practice else 384
    unit = 384 if practice else 768
    validate_head(row["action"], unit, (0, 1, 1, 0))
    validate_head(row["row"], unit, (0, 1, 0, 1))
    answers = total(row, "action")
    count(row["strict"], n)
    loss = row["loss"]
    need(type(loss) in (int, float) and math.isfinite(loss) and loss >= 0, "Invalid loss")
    if practice:
        need(row["strict"] == answers and row["stay"] is None and row["switch"] is None,
             "Invalid practice row")
    else:
        need(8*row["strict"] <= answers <= 7*n+row["strict"], "Invalid eight-view total")
        for key in ("switch", "stay"):
            count(row[key], n)
            need(row[key] >= row["strict"], "Paired successes missing")


def reconcile(data, original):
    """Require the same three histories and all original checkpoint fingerprints."""
    need(len(data) == len(SEEDS), "Missing seed")
    seen = set()
    histories = {}
    for seed, block in zip(SEEDS, data, strict=True):
        keys(block, ("protocol", "seed", "histories", "order"))
        need(block["seed"] == seed and block["protocol"] == "sss.key-selection.cadence.v1",
             "Wrong segment")
        pin(block["order"])
        need(block["order"] not in seen, "Repeated practice order")
        seen.add(block["order"])
        keys(block["histories"], ARMS)
        for arm, obj in block["histories"].items():
            keys(obj, ("models", "readings"))
            keys(obj["models"], map(str, ANCHORS))
            rows = obj["readings"]
            base = original[f"{seed}-aligned-{arm}"]
            cfg = base["settings"]
            need((cfg["seed"], cfg["layout"], cfg["arm"]) == (seed, "aligned", arm), "Wrong study")
            need(len(rows) == len(READINGS), "Incomplete segment")
            for step, row in zip(READINGS, rows, strict=True):
                keys(row, ("step", "fresh", "practice"))
                need(type(row["step"]) is int and row["step"] == step, "Wrong step")
                for split in ("practice", "fresh"):
                    now = row[split]
                    validate_read(now, split)
                    if step in ANCHORS:
                        point = base["points"][str(step)]
                        pin(obj["models"][str(step)])
                        need(point["model"] == obj["models"][str(step)], "Different model")
                        prior = point["panels"][split]
                        need([total(now, k) for k in ("action", "row")] ==
                             [prior["answers"], prior["helper"]], "Different actions or row prediction")
                        need(now["strict"] == prior["strict"] and now["loss"] == prior["action_loss"]
                             and all(now[k] == prior["both"].get(k) for k in ("stay", "switch")),
                             "Different group outcomes")
            histories[seed, arm] = rows
    return histories


def spans(points):
    """Maximal runs of observations below the full fresh group score."""
    result = []
    first = None
    for i, row in enumerate(points):
        if row["fresh"]["strict"] < 384:
            if first is None:
                first = i
        elif first is not None:
            result.append((first, i-1))
            first = None
    if first is not None:
        result.append((first, len(points)-1))
    return result


def summary(rows):
    runs = spans(rows)
    full = [r["step"] for r in rows if r["fresh"]["strict"] == 384]
    fresh = [r["fresh"] for r in rows]
    return dict(first_miss=rows[runs[0][0]]["step"] if runs else None,
                first_return=next((rows[j+1]["step"] for _, j in runs if j+1 < len(rows)), None),
                last_full=full[-1] if full else None,
                readings_below=sum(j-i+1 for i, j in runs),
                drops=sum(i > 0 for i, _ in runs),
                returns=sum(j+1 < len(rows) for _, j in runs),
                longest=max((j-i+1 for i, j in runs), default=0),
                lowest=min(r["strict"] for r in fresh),
                shared_loss=sum((r["fresh"]["strict"] < 384 and r["practice"]["strict"] < 1536)
                                for r in rows),
                row_held=sum(r["strict"] < 384 and total(r, "row") == 3072 for r in fresh),
                only_actions_full=sum(r["strict"] == 384 and total(r, "row") < 3072 for r in fresh))


def format_int(n):
    return f"{n:,}" if n is not None else "–"


def label(x):
    """Choices for each of the four true action classes in C, D, D, C order."""
    result = []
    for cls, target in zip(x["action"], "CDDC", strict=True):
        n = cls[0]
        result.append(target if n == 768 else ("C" if target == "D" else "D") if n == 0 else "?")
    return "".join(result)


def ordered(histories):
    for arm in ARMS:
        for seed in SEEDS:
            yield seed, arm, histories[seed, arm]


def table(histories):
    lines = [
        "# What the closer measurements show", "",
        "[Study](README.md) · [All readings](readings.csv) · [Timeline](timeline.svg)", "",
        "We inspected 257 points per history, every 96 updates from 24,576 through 49,152. "
        "A miss means at least one of 384 fresh groups failed. Every group requires eight "
        "correct paths. A dash marks an event that was never observed in the segment.", "",
        "| Schedule | Seed | First miss | First return | Last full | Below full / 257 |"
        " Drops | Returns | Longest streak below full | Minimum / 384 | Final choices |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|",
    ]
    for seed, arm, rows in ordered(histories):
        out = summary(rows)
        values = [out[k] for k in ("first_miss", "first_return", "last_full", "readings_below",
                                   "drops", "returns", "longest", "lowest")]
        lines.append(f"| {TITLE[arm]} | {seed} | " + " | ".join(map(format_int, values)) +
                     f" | {label(rows[-1]['fresh'])} |")
    lines += [
        "", "A drop or return counts a crossing between full and lower scores. Streaks count "
        "consecutive measurements. The first miss describes when we saw a change. Even "
        "two adjacent misses cannot tell us what happened at each intervening update.", "",
        "Final choices show the four decisions in display order. The first pair corresponds "
        "to C displayed first, the second pair to D first. Within each pair the key belongs "
        "to the first and then the second row. The desired sequence is CDDC. A question mark "
        "would signal that choices varied within that condition.", "",
        "## When did the two heads disagree?", "",
        "These are counts of readings out of 257. The row head still emits predictions after "
        "its loss weight reaches zero. In Action only it never received a training target.", "",
        "| Schedule | Seed | Practice and fresh action both below full | "
        "Fresh row perfect, action imperfect | Fresh action perfect, row imperfect |",
        "|---|---:|---:|---:|---:|",
    ]
    for seed, arm, rows in ordered(histories):
        out = summary(rows)
        lines.append(f"| {TITLE[arm]} | {seed} | {out['shared_loss']} | "
                     f"{out['row_held']} | {out['only_actions_full']} |")
    return "\n".join(lines) + "\n"


def csv_text(histories):
    result = StringIO()
    writer = csv.writer(result, lineterminator="\n")
    writer.writerow(["seed", "schedule", "updates", "practice_answers", "practice_row",
                     "practice_loss", "fresh_answers", "fresh_row", "fresh_loss", "fresh_groups",
                     "both_switch", "both_stay", "choice_pattern", "min_action_gap", "min_row_gap"])
    for seed, arm, rows in ordered(histories):
        for r in rows:
            x, y = r["practice"], r["fresh"]
            writer.writerow([seed, arm, r["step"], total(x, "action"), total(x, "row"), x["loss"],
                             total(y, "action"), total(y, "row"), y["loss"], y["strict"], y["switch"],
                             y["stay"], label(y), floor(y, "action"), floor(y, "row")])
    return result.getvalue()


def timeline(histories):
    """One interval per measurement, contiguous equal colors coalesced for accessibility."""
    dark, muted = "#142f3c", "#425b68"
    good, loss, helper, other = "#00735e", "#c04420", "#2d56a0", "#d2dae5"
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1420 954" '
             'width="1420" height="954" role="img">',
             '<title>Did the selector stay perfect?</title>',
             '<desc>Each row shows action and row prediction separately. Each column is one '
             'reading. Full counts are in readings.csv.</desc>',
             '<rect width="100%" height="100%" fill="#f6f8f9"/>',
             '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, s, size=16, color=muted, weight=400, align="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                     f'font-weight="{weight}" text-anchor="{align}">{escape(str(s))}</text>')

    def bar(x, y, w, h, color, title=""):
        element = f'<title>{escape(title)}</title>' if title else ""
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}">{element}</rect>')

    text(36, 53, "Did the selector stay perfect?", 35, dark, 700)
    text(36, 88, "Every 96 updates on the same fresh groups   ·   Two bands per run   ·   "
         "The three lines mark the earlier measurements", 18)
    for x, color, name in ((38, good, "Action perfect"), (274, loss, "Action below full"),
                           (557, helper, "Row perfect"), (789, other, "Row below full")):
        bar(x, 116, 29, 16, color)
        text(x+40, 131, name, 17, dark, 600)
    text(36, 178, "Schedule", 16, dark, 700)
    text(183, 178, "Seed", 16, dark, 700)
    for i in (0, 64, 128, 192, 256):
        text(288+4*i, 178, format_int(READINGS[i]), 17, dark, 600, "middle")
    for index, (seed, arm, rows) in enumerate(ordered(histories)):
        y = 201 + (index//3)*168 + (index % 3)*49
        if index % 3 == 0:
            bar(25, y-9, 1370, 154, "#ffffff")
            text(36, y+24, TITLE[arm], 17, dark, 700)
        text(183, y+24, seed, 17)
        for band, name in enumerate(("action", "row")):
            vals = [total(r["fresh"], name) for r in rows]
            colors = (good, loss) if name == "action" else (helper, other)
            h = 21 if not band else 9
            yy = y if not band else y+24
            i = 0
            while i < len(vals):
                j = i+1
                while j < len(vals) and vals[j] == vals[i]:
                    j += 1
                label_range = format_int(READINGS[i])
                if j > i+1:
                    label_range += " to " + format_int(READINGS[j-1])
                bar(286+i*4, yy, 4*(j-i), h, colors[int(vals[i] != 3072)],
                    f"{seed} {TITLE[arm]}, {label_range} updates, {name} {vals[i]:,}/3,072")
                i = j
    for x in (288, 800, 1312):
        parts.append(f'<path d="M{x} 188V844" fill="none" stroke="#102937" '
                     'stroke-width="1.5" stroke-dasharray="5 4"/>')
    text(36, 891, "The upper band shows actions. The thinner band shows matching-row predictions.",
         18, dark, 700)
    text(36, 923, "Perfect means 3,072 of 3,072. Colors show the saved readings only. "
         "Changes between readings can be missed.", 17)
    return "\n".join([*parts, "</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("counts", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    original = json.loads(args.counts.read_bytes())
    blocks = [json.loads((args.source / f"{seed}.json").read_bytes()) for seed in SEEDS]
    histories = reconcile(blocks, original)
    outputs = {"TIMING.md": table(histories), "readings.csv": csv_text(histories),
               "timeline.svg": timeline(histories)}
    args.out.mkdir()
    for filename, text in outputs.items():
        with (args.out / filename).open("x", encoding="utf8", newline="") as f:
            f.write(text)


if __name__ == "__main__":
    main()
