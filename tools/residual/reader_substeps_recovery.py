"""Separate recovery from newly correct groups at three fixed checkpoints."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_substeps import SIZES, aggregates, require
from .reader_substeps_compare import read

STEPS = (49152, 61440, 73728)
FOLLOWUP = (73728, 86016, 98304)
FAMILIES = ("familiar", "omitted")
LABELS = tuple(format(i, "03b") for i in range(8))


def histogram(masks):
    """Oldest bit first. Only whole six-view groups count."""
    require(len(masks) == 3 and len(masks[0]) > 0, "Expected three nonempty readings")
    counts = [0]*8
    for a, b, c in zip(*masks, strict=True):
        require(all(type(v) is int and v in (0, 1) for v in (a, b, c)), "Bad strict mask")
        counts[4*a+2*b+c] += 1
    return counts


def check(counts, cells):
    require(len(counts) == 8 and all(type(n) is int and n >= 0 for n in counts)
            and len(cells) == 3, "Invalid recovery counts")
    for j, cell in enumerate(cells):
        hits = sum(n for n, pattern in zip(counts, LABELS) if pattern[j] == "1")
        require(cell["membership"] == dict(n=sum(counts), strict=hits), "Wrong strict total")
        if j:
            def pair(code):
                return sum(n for n, pattern in zip(counts, LABELS) if pattern[j-1:j+1] == code)
            require(cell["change"] == dict(retained=pair("11"), gained=pair("01"), lost=pair("10")),
                    "Wrong adjacent intersection")


def score_pin(item):
    """Exclude adjacent comparisons, which depend on earlier private masks."""
    def stripped(x):
        if isinstance(x, list):
            return [stripped(v) for v in x]
        if isinstance(x, dict):
            return {k: stripped(v) for k, v in x.items() if k != "change"}
        return x
    return digest(stripped(item))


def endpoint(block, seed, step):
    d, row = block["design"], block["rows"][-1]
    require((d["arch"], d["schedule"], d["seed"], row["step"]) ==
            ("packet", "staged", seed, step), "Wrong history")
    return row["scores"]


def window(end):
    require(end in (STEPS[-1], FOLLOWUP[-1]), "Unregistered three-reading window")
    return STEPS if end == STEPS[-1] else FOLLOWUP


def survival(values):
    """Count the original successes still correct at each later reading and at both."""
    require(len(values) == 8 and all(type(n) is int and n >= 0 for n in values), "Bad bins")
    original = sum(values[4:])
    always = values[7]
    return (original, values[6]+always, values[5]+always, always,
            f"{100*always/original:.2f}" if original else "—")


def extract(seed, sources, end=STEPS[-1]):
    """Read private directories in order. Return only counts and identity checks."""
    require(seed in SEEDS and len(sources) == 3, "Missing endpoint")
    steps = window(end)
    blocks = [read(folder) for folder in sources]
    scores = [endpoint(b, seed, step) for b, step in zip(blocks, steps, strict=True)]
    for a, b in zip(blocks, blocks[1:]):
        require(b["design"]["parent"] == a["sha256"] and
                b["design"]["boundary"] == a["rows"][-1]["model"], "Broken continuity")
    counts = {p: {f: histogram([s[p]["native"]["cells"][f]["groups"] for s in scores])
                  for f in FAMILIES} for p in SIZES}
    for s in scores:
        aggregates(s, {})
    return dict(seed=seed, pins=[b["sha256"] for b in blocks],
                scores=[score_pin(s) for s in scores], counts=counts)


def audit(records, end=STEPS[-1]):
    from .reader_substeps_field_summary import table
    from .reader_substeps_trajectories import extended_cohort

    require(tuple(r["seed"] for r in records) == SEEDS, "Incomplete or reordered cohort")
    steps = window(end)
    runs, _ = extended_cohort(end)
    rows, kept = [], []
    for record in records:
        seed = record["seed"]
        blocks = runs[seed][-3:]
        scores = [endpoint(b, seed, step) for b, step in zip(blocks, steps, strict=True)]
        counts = record["counts"]
        require(set(record) == {"seed", "pins", "scores", "counts"} and set(counts) == set(SIZES)
                and record["pins"] == [b["sha256"] for b in blocks]
                and record["scores"] == [score_pin(s) for s in scores], "Different source")
        for panel in SIZES:
            require(set(counts[panel]) == set(FAMILIES), "Incomplete families")
            for family in FAMILIES:
                values = counts[panel][family]
                check(values, [s[panel]["native"]["cells"][family] for s in scores])
                rows.append((seed, panel, family, *values))
                if steps == FOLLOWUP:
                    kept.append((seed, panel, family, *survival(values)))
    result = table("Seed|Panel|Programs|"+"|".join(LABELS), rows)
    if kept:
        result += "\n\n" + table("Seed|Panel|Programs|At 73728|Also 86016|Also 98304|All|All %", kept)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--sources", nargs=9, type=Path, help="Seed first, then increasing step")
    parser.add_argument("--end", type=int, choices=(STEPS[-1], FOLLOWUP[-1]), default=STEPS[-1])
    args = parser.parse_args()
    if args.sources:
        result = [extract(seed, args.sources[3*i:3*i+3], args.end) for i, seed in enumerate(SEEDS)]
        print(audit(result, args.end))
        with args.report.open("x") as out:
            print(json.dumps(result, separators=(",", ":")), file=out)
    else:
        print(audit(json.loads(args.report.read_bytes()), args.end))
