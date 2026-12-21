"""Summarize matched starting-rate and shape interventions from SSS receipts."""

import argparse
import json
from pathlib import Path

from .interventions import START_RATES
from .plateau import read_run
from .shapes import SHAPES, parameters
from .results_matrix import match, emit, write


def plan_sizes():
    return [
        ("dense8", 7_901_440, f"q{bits}-sum4", rate)
        for bits in range(1, 9)
        for rate in START_RATES
    ]


def collect(root, kind, seeds, limit, partial=False):
    if not seeds or len(set(seeds)) != len(seeds) or limit <= 0:
        raise ValueError("A positive observation and distinct seeds are required")
    if kind == "rates":
        plan = plan_sizes()
    elif kind == "shapes":
        plan = [(shape, parameters(shape), "q4-stream", 0.00055) for shape in SHAPES]
    else:
        raise ValueError("Unknown screen")
    reference = None
    for seed in seeds:
        initials = {}
        packed = {}
        for shape, count, mode, rate in plan:
            if kind == "rates":
                folder = root / str(seed) / format(rate, ".11f").rstrip("0") / mode
            else:
                folder = root / shape / str(seed)
            if partial and not (folder / f"r{limit:06d}" / "assessment.json").is_file():
                continue
            meta = json.loads((folder / "baseline.json").read_bytes())
            init, rows = read_run(folder, limit)
            if meta.get("start_rate", 0.00055) != rate or (
                kind == "rates" and "start_rate" not in meta
            ):
                raise ValueError("Starting rate mismatch")
            if (
                initials.setdefault(shape, init) != init
                or meta["from_start"]["mode"] != mode
            ):
                raise ValueError("Mismatched initial weights or codec")
            key = shape, mode
            q = meta["from_start"]["packed_initial"]
            if packed.setdefault(key, q) != q:
                raise ValueError("Mismatched initial codes")
            if reference is None:
                reference = rows
            match(reference, rows)
            for row in emit(folder, rows, kind, mode, seed):
                yield dict(
                    profile=shape,
                    parameters=count,
                    active_parameters=count,
                    peak_rate=rate,
                    **row,
                )


def save(rows, out):
    if not rows:
        raise ValueError("No complete observations")
    out.mkdir(exist_ok=True, parents=True)
    write(
        out / "rounds.csv",
        (
            {k: v for k, v in r.items() if k not in ("skills", "fresh_skills")}
            for r in rows
        ),
    )
    write(
        out / "skills.csv",
        (
            {
                **{k: r[k] for k in ("profile", "peak_rate", "mode", "seed", "round")},
                "skill": skill,
                "exact": value,
                "fresh": r["fresh_skills"][skill.removeprefix("ascii.")],
            }
            for r in rows
            for skill, value in r["skills"].items()
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("kind", choices=["rates", "shapes"])
    p.add_argument("limit", type=int)
    p.add_argument("seeds", type=int, nargs="+")
    p.add_argument("--partial", action="store_true")
    a = p.parse_args()
    data = list(collect(a.root, a.kind, a.seeds, a.limit, a.partial))
    save(data, a.out)
    print(len(data), "verified round records")
