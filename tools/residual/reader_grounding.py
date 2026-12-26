"""Audit paired copy grounding, including all failures, without releasing family masks."""

import argparse
from dataclasses import asdict
from functools import lru_cache
import json
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_ports import CURRICULA, SEEDS, STEPS, controls, panels, practice, schedule
from sss.suites.ascii_school.reader_transfer import VARIANTS
from .reader_evidence import check_score

ROTATION = (("sequence_on", "packet_on", "packet_off"),
            ("packet_on", "sequence_on", "sequence_off"),
            ("packet_off", "sequence_off", "sequence_on"),
            ("sequence_off", "packet_off", "packet_on"))
SIZE = dict(base=192, extra=48, unsupported=48)


def layout(block):
    if block not in range(1, 5):
        raise ValueError("Unknown block")
    return [(seed, cell, mode) for seed, cell in zip(SEEDS, ROTATION[block-1], strict=True)
            for mode in CURRICULA]


@lru_cache(None)
def references(seed, split):
    return {name: (digest([g[v].tokens() for g in groups for v in VARIANTS]), controls(groups))
            for name, groups in panels(seed, split).items()}


def counts(groups, hits):
    bins = {}
    for i, g in enumerate(groups):
        pair = tuple(sorted(row[-1] for row in g["original"].rows))
        bins.setdefault(pair, []).append(i in hits)
    if any(len(x) != 16 for x in bins.values()):
        raise ValueError("Wrong family grouping")
    # First occurrence in the generator indexes unordered pairs before alphabet remapping.
    return [sum(x) for x in bins.values()]


def reduce(root, seed, cell, mode):
    path = root/str(seed)/(cell+"-"+mode)
    run = json.loads((path/"run.json").read_bytes())
    if file_sha256(path/"endpoint.pt") != run["sha256"]:
        raise ValueError("Broken seal")
    seen, last = {}, {}
    for r in run["rows"]:
        if r != json.loads((path/f'step-{r["step"]}.json').read_bytes()):
            raise ValueError("Probe mismatch")
        for split in ("validation", "confirmation"):
            for name, point in r.get(split, {}).items():
                key = split, name
                flags = point.pop("groups")
                good = {i for i, bit in enumerate(flags) if bit}
                if (len(flags) != SIZE[name] or not set(flags) <= {0, 1}
                        or len(good) != point["stages"][-1]["strict"]):
                    raise ValueError("Bad mask")
                if key in last:
                    old = last[key]
                    point["change"] = dict(retained=len(good & old), gained=len(good-old),
                                           lost=len(old-good), recovered=len((good-old) & seen[key]))
                    if split == "confirmation":
                        point["pairs"] = counts(panels(seed, split)[name], old & good)
                last[key] = good
                seen.setdefault(key, set()).update(good)
    return run


def validate_point(point, reference, n):
    if ("groups" in point or (point["panel"], point["controls"]) != reference
            or len(point["stages"]) != 4 or set(point["patches"]) != {"oracle", "wrong", "mask", "exchange"}
            or set(point["direct"]) != {"native", "helper", "oracle", "wrong"}):
        raise ValueError("Different panel")
    for score in [point["copy"], *point["stages"], *point["patches"].values(), *point["direct"].values()]:
        check_score(score, n)
    d, last = point["direct"], point["stages"][-1]
    if (d["oracle"]["strict"] != n or d["wrong"]["exact"]
            or d["native"]["exact"] != last["top"] or d["helper"]["exact"] != last["location"]):
        raise ValueError("Different locator")


def progress(point, prior, ever, n, confirmation):
    now = point["stages"][-1]["strict"]
    if prior is None:
        if "change" in point or "pairs" in point:
            raise ValueError("Spurious history")
        return now, now
    d = point["change"]
    if (min(d.values()) < 0 or d["retained"]+d["lost"] != prior or d["retained"]+d["gained"] != now
            or d["recovered"] > min(d["gained"], ever-prior)):
        raise ValueError("Invalid retention")
    seen = ever+d["gained"]-d["recovered"]
    if seen > n or ("pairs" in point) != confirmation:
        raise ValueError("Invalid history")
    if confirmation:
        bins = point["pairs"]
        if len(bins)*16 != n or sum(bins) != d["retained"] or any(type(x) != int or x not in range(17) for x in bins):
            raise ValueError("Invalid pair counts")
    return now, seen


def verify_run(run, seed, cell, mode):
    d = run["design"]
    banks = [digest([asdict(e) for e in examples]) for examples in practice(seed, mode)]
    if ((d["seed"], d["cell"], d["curriculum"]) != (seed, cell, mode)
            or d["practice"] != banks or d["order"] != digest(schedule(seed))
            or tuple(d["steps"]) != STEPS or d["restart"]["step"] != 2 or d["restart"]["split"] != 1
            or d["parameters"] != 30451712 or d["initial"] != run["rows"][0]["model"]
            or d["tokens"] != 202752 or d["targets"] != 36864 or d["device"] != "cuda"
            or min(run["peak"], run["save_s"]) <= 0 or len(bytes.fromhex(run["sha256"])) != 32):
        raise ValueError("Wrong training design")
    history = {}
    for r, step in zip(run["rows"], STEPS, strict=True):
        held = step >= STEPS[-2]
        if (step != r["step"] or ("confirmation" in r) != held or not 0 <= r["fit"][0] <= 576
                or not 0 <= r["fit"][1] <= 192 or not 0 <= r["train_s"] < r["elapsed"] <= run["elapsed"]
                or r["probe_s"] <= 0):
            raise ValueError("Bad reading")
        for split in ("validation", "confirmation") if held else ("validation",):
            refs = references(seed, split)
            if set(refs) != set(r[split]):
                raise ValueError("Incomplete panels")
            for name, p in r[split].items():
                validate_point(p, refs[name], SIZE[name])
                key = split, name
                history[key] = progress(p, *history.get(key, (None, 0)), SIZE[name], split == "confirmation")


def gate(run, name):
    n = SIZE[name]
    points = [r["confirmation"][name] for r in run["rows"][-2:]]
    copy = min(p["copy"]["exact"] for p in points)
    negative = max(p["patches"][k]["strict"] for p in points for k in ("mask", "exchange"))
    kept = points[-1]["change"]["retained"]
    return dict(copy=copy, retained=kept, negative=negative,
                passed=name != "unsupported" and min(copy, kept)*100 >= 95*n and negative*100 <= 5*n)


def audit(runs, block):
    starts = {}
    for run, key in zip(runs, layout(block), strict=True):
        verify_run(run, *key)
        seed = key[0]
        start = run["design"]["initial"]
        if starts.setdefault(seed, start) != start:
            raise ValueError("Unmatched starts")


def interval(matrix):
    rng = Random(7511)
    n = len(matrix[0])
    if len(matrix) != 3 or n not in (3, 12) or any(len(a) != n for a in matrix):
        raise ValueError("Incomplete contrast")
    draws = []
    for _ in range(2000):
        seeds = rng.choices(range(3), k=3)
        pairs = rng.choices(range(n), k=n)
        draws.append(sum(matrix[s][i] for s in seeds for i in pairs))
    draws.sort()
    return dict(delta=list(map(sum, matrix)), total=3*n*16, low=draws[49], high=draws[1949])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--block", type=int, choices=range(1, 5), required=True)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    if a.source:
        runs = [reduce(a.source, *x) for x in layout(a.block)]
        audit(runs, a.block)
        with a.path.open("x") as out:
            for r in runs:
                print(json.dumps(r, separators=(",", ":"), allow_nan=False), file=out)
    runs = list(map(json.loads, a.path.read_bytes().splitlines()))
    audit(runs, a.block)
    print(file_sha256(a.path))
    for run, key in zip(runs, layout(a.block), strict=True):
        print(*key, round(run["elapsed"], 2), *(gate(run, name) for name in SIZE))


if __name__ == "__main__":
    main()
