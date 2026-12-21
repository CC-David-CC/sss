"""Read pinned aggregate tables. These can support descriptive contrasts only."""

import csv
from collections import defaultdict
from math import isclose
from statistics import mean

from sss.records import file_sha256

from . import SKILLS
from .interventions import PAIRED_BATCH, batch_order, multiplier
from .residual_report import require
from .results_matrix import summaries

PINNED = {
    "matrix/skills.csv": "5855273857b6b7b885584313d83c75b8824f00e1cd0b9ea87e116109dd4993d2",
    "matrix/rounds.csv": "61aea127b034388f3837dff803a16c03a2b704e8b9805c4e3ad2b80d2efa0e4a",
    "matrix/summary.csv": "bbdd2387cc7dbf7a674438f9fc5196a48d307cd57c5ab950f0a59e9c544d7e5f",
    "cycles/summary.csv": "98535e8d2f2be311845ec2befec1ef996913970ca849dc1543d2711e72925701",
    "lookup96/keys.csv": "79d81ef198d19d5443f41ec61f4e4e4042974d35ab13650c61328ca50fb19916",
}

PAIRS = (
    "eighth",
    "step-low-first",
    "step-high-first",
    "big-fixed",
    "big-low",
    "big-high",
)


def effects(row):
    a, b, c, d, e, f = (row[k] for k in PAIRS)
    return {
        "batch": d - a,
        "low32": b - a,
        "high32": c - a,
        "low48": e - d,
        "high48": f - d,
        "phase32": c - b,
        "phase48": f - e,
        "interaction": (f - e) - (c - b),
    }


def import_history(root):
    sources = {}

    def read(filename):
        f = root / filename
        before = file_sha256(f)
        require(before == PINNED[filename], "Unexpected historical snapshot")
        with f.open() as h:
            records = list(csv.DictReader(h))
        require(before == file_sha256(f), "Historical file changed")
        sources[filename] = before
        return records

    def key(r):
        return r["group"], r["mode"], int(r["seed"]), int(r["round"])

    by_skill = defaultdict(dict)
    for s in read("matrix/skills.csv"):
        group = by_skill[key(s)]
        name = s["skill"].removeprefix("ascii.")
        require(name in SKILLS and name not in group, "Unexpected skill")
        group[name] = (int(s["exact"]), int(s["fresh"]))
    matrix = {}
    for r in read("matrix/rounds.csv"):
        k = key(r)
        require(k not in matrix and set(by_skill[k]) == set(SKILLS), "Mismatched round")
        for field in (
            "training_bytes",
            "round_bytes",
            "round",
            "seed",
            "tokens",
            "exact",
            "lost",
            "fresh",
        ):
            r[field] = int(r[field])
        for field in ("training_tps", "decode_tps"):
            r[field] = float(r[field])
        for j, metric in enumerate(("exact", "fresh")):
            require(
                sum(x[j] for x in by_skill[k].values()) == r[metric], "Incorrect sum"
            )
        matrix[k] = r
    require(matrix.keys() == by_skill.keys(), "Different round coverage")
    bins = list(summaries(matrix.values()))
    expected = read("matrix/summary.csv")
    require(len(expected) == len(bins), "Wrong summary coverage")
    for a, b in zip(expected, bins, strict=True):
        require(
            all(
                a[k] == v
                if isinstance(v, str)
                else isclose(float(a[k]), v, rel_tol=1e-12)
                for k, v in b.items()
            ),
            "Historical summary mismatch",
        )
    groups = defaultdict(dict)
    for c in read("cycles/summary.csv"):
        seed = int(c["seed"])
        mode = c["mode"]
        require(mode not in groups[seed], "Duplicate cycle arm")
        rows = [matrix["update", mode, seed, r] for r in range(257, 273)]
        require(int(c["final"]) == rows[-1]["exact"], "Different final count")
        for field in ("exact", "fresh", "lost"):
            require(
                float(c[field]) == mean(r[field] for r in rows), "Different cycle means"
            )
        groups[seed][mode] = c
    cycles = []
    for seed, arms in sorted(groups.items()):
        missing = sorted(set(PAIRS) - arms.keys())
        rec = {
            "seed": seed,
            "first": 257,
            "last": 272,
            "missing": missing,
            "metrics": {},
        }
        if not missing:
            for field in ("exact", "fresh", "lost", "final"):
                r = {k: float(arms[k][field]) for k in PAIRS}
                rec["metrics"][field] = {"values": r, **effects(r)}
        cycles.append(rec)
    schedule = {}
    for mode in PAIRS:
        widths = batch_order(mode) if mode in PAIRED_BATCH else (32, 32)
        rates = [0.00055 * multiplier(mode, 16385 + i) for i in range(1024)]
        require(
            isclose(sum(rates), 1024 * 0.00006875) and sum(widths) * 512 == 32768,
            "Unequal schedule",
        )
        schedule[mode] = {
            "batch": widths,
            "first": rates[0],
            "second": rates[1],
            "total_rate": sum(rates),
            "updates": len(rates),
            "actual_per_step": None,
        }
    look = read("lookup96/keys.csv")
    lookup = {}
    for mode in ("reuse", "independent"):
        selected = [r for r in look if r["mode"] == mode]
        require(
            sorted(int(r["seed"]) for r in selected) == [4201, 4202, 4203],
            "Incomplete lookup rows",
        )
        lookup[mode] = {
            k: sum(int(r[k]) for r in selected)
            for k in ("tables", "constant", "correct_initial", "all_six")
        }
    return {
        "sources": sources,
        "rounds": len(matrix),
        "skills": sum(map(len, by_skill.values())),
        "matrix": bins,
        "cycles": cycles,
        "schedule": schedule,
        "lookup": lookup,
    }
