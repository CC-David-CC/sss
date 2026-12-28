"""Check strict group continuity from the first practice fit to the final pair."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_lag import BASE, BLOCKS
from .reader_substeps import SIZES, aggregates, require, turnover
from .reader_substeps_fields import ROOT
from .reader_substeps_lag import FIRST, MILESTONES, STEP, classify
from .reader_substeps_lag_check import verify


def survival(masks):
    """The last two boundaries must both be later than the practice anchor."""
    n = len(masks[0]) if masks else 0
    require(n > 0 and all(len(row) == n and all(type(x) is int and x in (0, 1) for x in row)
                          for row in masks), "Bad observations")
    if len(masks) < 3:
        return None
    # Partition final-pair successes according to the entire observed suffix.
    continuous = returned = gained = 0
    for path in zip(*masks, strict=True):
        if not all(path[-2:]):
            continue
        if all(path):
            continuous += 1
        elif path[0]:
            returned += 1
        else:
            gained += 1
    return dict(continuous=continuous, returned=returned, gained=gained,
                absent=sum(masks[0])-continuous-returned)


def bounds(cells, row):
    """Check necessary count identities and bounds without disclosing private masks."""
    if len(cells) < 3:
        require(row is None, "Insufficient follow-up")
        return
    sizes = [c["membership"]["n"] for c in cells]
    hits = [c["membership"]["strict"] for c in cells]
    n = sizes[0]
    changes = [c["change"] for c in cells[1:]]
    require(all(v == n for v in sizes) and all(type(x) is int and 0 <= x <= n for x in hits),
            "Different or invalid group counts")
    for a, b, change in zip(hits[:-1], hits[1:], changes, strict=True):
        kept = change["retained"]
        require(type(kept) is int and max(0, a+b-n) <= kept <= min(a, b)
                and change["lost"] == a-kept and change["gained"] == b-kept, "Broken interval")
    fields = ("continuous", "returned", "gained", "absent")
    require(type(row) is dict and set(row) == set(fields)
            and all(type(v) is int and 0 <= v <= n for v in row.values()), "Invalid count")
    continuous, returned, gained, absent = (row[k] for k in fields)
    require(continuous+returned+gained == changes[-1]["retained"]
            and continuous+returned+absent == hits[0] and gained <= n-hits[0],
            "Inconsistent final overlap")
    require(continuous <= min(c["retained"] for c in changes)
            and returned+absent <= sum(c["lost"] for c in changes)
            and returned <= sum(c["lost"] for c in changes[:-2])
            and gained+returned <= sum(c["gained"] for c in changes[:-1]), "Impossible history")


def outcome(blocks):
    """Accept full composition histories on a single staged packet seed."""
    points = {}
    for i, block in enumerate(blocks):
        row = block["rows"][-1]
        require(row["step"] == FIRST+i*STEP, "Missing composition reading")
        points[row["step"]] = tuple(row["scores"][p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                                    for p in ("practice", "fresh"))
    require(points, "No history")
    return classify(points, max(points))


def measure(blocks, private=None, saved=None):
    """Reduce ordered private masks or replay the bounds against checked public blocks."""
    require((private is None) != (saved is None), "Choose one evidence source")
    result = outcome(blocks)
    anchor = result["first_fit"]
    index = (anchor-FIRST)//STEP if anchor else len(blocks)
    pins = [b["sha256"] for b in blocks]
    require(len(set(pins)) == len(pins), "Duplicate endpoint")
    if private is not None:
        require(len(private) == len(blocks), "Incomplete private history")
        for src, ref in zip(private, blocks, strict=True):
            require(src["sha256"] == ref["sha256"] and src["design"] == ref["design"]
                    and src["rows"][-1]["model"] == ref["rows"][-1]["model"]
                    and src["rows"][-1]["step"] == ref["rows"][-1]["step"], "Different readers")
    records = {}
    for split, size in SIZES.items():
        for name, width in (("familiar", 36), ("omitted", 12)):
            key = f"{split}/{name}"
            cells = [b["rows"][-1]["scores"][split]["native"]["cells"][name] for b in blocks]
            n = size//24*width
            require(all(c["membership"]["n"] == n for c in cells), "Wrong panel")
            if private is not None:
                masks = [b["rows"][-1]["scores"][split]["native"]["cells"][name]["groups"]
                         for b in private]
                for pos, (mask, cell) in enumerate(zip(masks, cells, strict=True)):
                    require(len(mask) == n and all(type(v) is int and v in (0, 1) for v in mask)
                            and sum(mask) == cell["membership"]["strict"], "Different strict total")
                    if pos:
                        require(turnover(masks[pos-1], mask) == cell["change"], "Different turnover")
                record = survival(masks[index:]) if anchor else None
            else:
                record = saved["counts"][key]
            bounds(cells[index:], record)
            records[key] = record
    report = dict(pins=pins, lag=result, counts=records)
    require(saved is None or saved == report, "Unmatched summary")
    return report


def native_pin(block):
    """Commit to all native scores at a composition boundary, including adjacent turnover."""
    row = block["rows"][-1]
    return digest([block["sha256"], block["design"], row["step"], row["model"],
                   {p: row["scores"][p]["native"] for p in SIZES}])


def field_masks(field, first):
    """The first composition report already compares native groups to its field parent."""
    row = field["rows"][-1]
    require(row["step"] == FIRST-STEP and field["sha256"] == first["design"]["parent"]
            and row["model"] == first["design"]["boundary"], "Wrong field parent")
    previous = {}
    aggregates({p: dict(native=deepcopy(row["scores"][p]["native"])) for p in SIZES}, previous)
    return previous


def from_private(sources, pins, field):
    """Check compact bindings on the machine holding the per-request flags."""
    previous, public = field_masks(field, sources[0]), []
    for block, pin in zip(sources, pins, strict=True):
        row = block["rows"][-1]
        scores = {p: dict(native=deepcopy(row["scores"][p]["native"])) for p in SIZES}
        aggregates(scores, previous)
        replay = dict(sha256=block["sha256"], design=block["design"],
                      rows=[dict(step=row["step"], model=row["model"], scores=scores)])
        require(native_pin(replay) == pin, "Different native boundary")
        public.append(replay)
    return measure(public, private=sources)


def histories(end):
    from .reader_substeps_trajectories import extended_cohort

    require(end in MILESTONES, "Unregistered milestone")
    runs, _ = extended_cohort(BASE)
    for seed, blocks in runs.items():
        for step in BLOCKS:
            path = ROOT/f"lag-{seed}-{step}.json"
            run = verify(json.loads(path.read_bytes()), blocks[-1])
            require(run["rows"][-1]["step"] == step, "Wrong continuation step")
            blocks.append(run)
            if step == end:
                break
    return {seed: blocks[2:] for seed, blocks in runs.items()}


if __name__ == "__main__":
    from .reader_substeps_compare import read

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", type=int, choices=MILESTONES)
    parser.add_argument("seed", type=int, choices=(7612, 7613, 7614))
    parser.add_argument("summary", type=Path)
    parser.add_argument("--field", type=Path)
    parser.add_argument("--sources", type=Path, nargs="+")
    args = parser.parse_args()
    history = histories(args.end)[args.seed]
    if bool(args.sources) != bool(args.field):
        parser.error("Supply the field parent and composition sources together")
    if args.sources:
        summary = from_private([read(d) for d in args.sources], [native_pin(b) for b in history],
                               read(args.field))
        with args.summary.open("x") as handle:
            print(json.dumps(summary, separators=(",", ":"), allow_nan=False), file=handle)
    else:
        summary = measure(history, saved=json.loads(args.summary.read_bytes()))
    print(args.seed, args.end, summary["lag"], summary["counts"])
