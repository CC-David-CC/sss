"""Measure single-read continuity across the field switch without exporting group flags."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from .reader_substeps import SIZES, aggregates, require


def continuity(rows):
    require(len(rows) == 6 and all(len(row) == len(rows[0]) > 0 for row in rows)
            and all(type(x) is int and x in (0, 1) for row in rows for x in row), "Invalid switch history")
    # The two V readings and the final two F readings are disjoint windows.
    before = after = shared = sustained = 0
    for a, b, c, d, e, f in zip(*rows, strict=True):
        before += a*b
        after += e*f
        shared += a*b*e*f
        sustained += a*b*c*d*e*f
    return dict(before=before, after=after, shared=shared, sustained=sustained)


def switch(value, fields):
    masks, reports = {k: [] for k in SIZES}, []
    previous = {}
    for folder, end in ((value, 12288), (fields, 24576)):
        data = json.loads((folder/"run.json").read_bytes())
        if end == 24576:
            require(data["design"]["parent"] == parent, "Broken link")
        parent = data["sha256"]
        for row in data["rows"]:
            step = row["step"]
            require(row == json.loads((folder/f"step-{step}.json").read_bytes()), "Changed reading")
            if step >= 9216:
                require(step == 9216+3072*len(masks["fresh"]) and step <= end, "Missing reading")
                for split, n in SIZES.items():
                    bits = row["scores"][split]["fields"]["26"]["groups"]
                    require(len(bits) == n, "Changed groups")
                    masks[split].append(bits)
            aggregates(row["scores"], previous)
        require(data["rows"][-1]["step"] == end, "Wrong boundary")
        reports.append(digest(data))
    return dict(reports=reports, counts={split: continuity(rows) for split, rows in masks.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folders", nargs=2, type=Path)
    print(json.dumps(switch(*parser.parse_args().folders), allow_nan=False))
