"""Pair sealed development replays. Only summaries leave the private workspace."""

import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import mean

from sss.records import digest
from sss.suites.ascii_school.displacement import LATE, movement, tables
from sss.suites.ascii_school.lookup_replay import paired_interval, verify_measurement
from sss.suites.ascii_school.residual_report import HASH, read, require
from sss.suites.ascii_school.row_analysis import panel_digest

EVENTS = {"complete", "delimiter"} | {
    s + str(i) for s in ("char", "stop") for i in range(6)
}


def validate_failures(r):
    verify_measurement(r)
    choices, errors = r["chosen"], r["failures"]
    movement(choices, choices)
    require(
        len(errors) == 6 and all(k in EVENTS for k in errors), "Unknown token failure"
    )
    correct = [i == j for i, j in enumerate(choices)]
    require(
        sum(correct) == r["first"]
        and errors.count("complete") == r["exact"]
        and all(
            (kind not in ("stop0", "char0")) == ok
            for kind, ok in zip(errors, correct, strict=True)
        ),
        "Token classification disagrees with greedy prediction",
    )


def prompt_id(group, location):
    inputs = []
    for data, mask in group:
        prefix = data[: mask.index(1)]
        if location == "after":
            intro, rest = prefix[:-2].split(b"Read the value next to ")
            key, body = rest.split(b". Give it exactly.\n")
            prefix = (
                intro
                + body
                + b"\nRead the value next to "
                + key
                + b". Give it exactly."
                + prefix[-2:]
            )
        inputs.append(prefix)
    require(len(set(map(len, inputs))) == 1, "Variable prompt length")
    return len(inputs[0]), digest([item.hex() for item in inputs])


def compare(root):
    locs = ("before", "after")
    layout = [
        (i, group) for i, width, offset, group in tables() if width == 6 and offset == 0
    ]
    require(len(layout) == 48, "Incomplete development layout")
    summaries, effects = (
        [],
        {k: [[] for _ in layout] for k in ("exact", "first", "constant")},
    )
    for seed, checkpoint in LATE.items():
        name = f"{seed}-512.json"
        data = read(root / f"position-{seed}" / name)
        control = read(root / f"copy-{seed}" / name)
        require(
            (data["seed"], data["round"], data["checkpoint"]) == (seed, 512, checkpoint)
            and HASH.fullmatch(data["candidate"])
            and all(
                data[k] == control[k]
                for k in ("candidate", "seed", "round", "checkpoint")
            )
            and len(data["rows"]) == 96
            and len(control["rows"]) == 192,
            "Wrong model or incomplete tables",
        )
        counts = {loc: Counter() for loc in locs}
        errors = {loc: Counter() for loc in locs}
        transitions = Counter()
        for i, group in layout:
            pre, post = data["rows"][2 * i : 2 * i + 2]
            old = control["rows"][4 * i]
            require(
                old["width"] == 6
                and old["offset"] == 0
                and all(
                    pre[k] == old[k]
                    for k in (
                        "index",
                        "panel",
                        "chosen",
                        "distinct",
                        "changed",
                        "first",
                        "exact",
                        "correct_p",
                        "shift",
                    )
                ),
                "Historical replay mismatch",
            )
            for location, r in zip(locs, (pre, post), strict=True):
                require(
                    (r["index"], r["panel"], r["location"])
                    == (i, panel_digest(group), location)
                    and (r["prefix_length"], r["prompts"])
                    == prompt_id(group, location),
                    "Unexpected prompt or order",
                )
                validate_failures(r)
                counts[location].update(
                    first=r["first"], exact=r["exact"], constant=int(r["distinct"] == 1)
                )
                errors[location].update(r["failures"])
            for a, b in zip(pre["failures"], post["failures"], strict=True):
                transitions[
                    ("retained" if b == "complete" else "lost")
                    if a == "complete"
                    else ("gained" if b == "complete" else "neither")
                ] += 1
            for k in effects:

                def value(row, k=k):
                    return int(row["distinct"] == 1) if k == "constant" else row[k] / 6

                effects[k][i].append(100 * (value(post) - value(pre)))
        summaries.append(
            {
                "seed": seed,
                "checkpoint": checkpoint,
                "counts": counts,
                "outcomes": errors,
                "transitions": {
                    key: transitions[key]
                    for key in ("retained", "lost", "gained", "neither")
                },
            }
        )
    return {
        "round": 512,
        "tables": 48,
        "keys_per_table": 6,
        "per_seed": summaries,
        "after_minus_before_pp": {
            k: paired_interval([mean(group) for group in values])
            for k, values in effects.items()
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("report", type=Path)
    args = p.parse_args()
    result = compare(args.root)
    with args.report.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
