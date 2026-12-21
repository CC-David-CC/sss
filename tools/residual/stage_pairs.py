"""Pair sealed stage receipts, keeping missing cells and unmatched means explicit."""

import argparse
from pathlib import Path
from statistics import mean

from sss.suites.ascii_school.precision_path import SEEDS
from sss.suites.ascii_school.residual_report import HASH, read, require
from sss.suites.ascii_school.results_matrix import write

DOC = Path(__file__).resolve().parents[2] / "docs/residual/fixture-v1"
METRICS = (
    "fresh",
    "exact",
    "stable",
    "lost",
    "gained",
    "validation_loss",
    "train_loss",
)


def summarize(items, end):
    require(end in (272, 288, 304), "Invalid horizon")
    observed = {}
    matching = {}
    for item in items:
        s, m = item["seed"], item["arm"]
        require(
            s in SEEDS
            and m in ("stay", "jump", "ladder")
            and item["end"] == end
            and (s, m) not in observed,
            "Unexpected or duplicate cell",
        )
        (ref,) = [
            r
            for r in read(DOC / f"rate-{m}-v1.json")["runs"]
            if r["seed"] == s and r["treatment"] == f"{m}-quarter-q4"
        ]
        c = item["config"]
        require(
            c == ref["config"]
            and all(HASH.fullmatch(item[k]) for k in ("checkpoint", "archive")),
            "Unexpected source",
        )
        rows = item["rounds"]
        require(
            [r["round"] for r in rows] == list(range(end - 15, end + 1)),
            "Incomplete stage",
        )
        for r in rows:
            key = (s, r["round"])
            match = (c["parent"], c["implementation"], r["matched_inputs"], r["tokens"])
            require(
                HASH.fullmatch(r["matched_inputs"])
                and matching.setdefault(key, match) == match,
                "Unpaired inputs",
            )
            require(
                0 <= r["fresh"] <= 168
                and 0 <= item["stable"] <= r["exact"] <= 675
                and r["retained"] + r["gained"] == r["exact"],
                "Invalid counts",
            )
        result = {k: mean(r[k] for r in rows) for k in METRICS if k != "stable"}
        require(result == item["means"], "Changed summary")
        observed[s, m] = dict(**result, stable=item["stable"])
    for control in ("stay", "jump"):
        pairs = []
        for s in SEEDS:
            missing = [m for m in ("ladder", control) if (s, m) not in observed]
            delta = {}
            if not missing:
                delta = {
                    k: observed[s, "ladder"][k] - observed[s, control][k]
                    for k in METRICS
                }
                pairs.append(delta)
            yield dict(
                end=end,
                seed=s,
                control=control,
                pairs=int(not missing),
                missing=" ".join(missing),
                **{k: delta.get(k) for k in METRICS},
            )
        complete = len(pairs) == len(SEEDS)
        yield dict(
            end=end,
            seed="Mean",
            control=control,
            pairs=len(pairs),
            missing="" if complete else "incomplete",
            **{k: mean(p[k] for p in pairs) if complete else None for k in METRICS},
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end", type=int)
    p.add_argument("output", type=Path)
    p.add_argument("inputs", nargs="+", type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "New output only")
    write(a.output, list(summarize([read(path) for path in a.inputs], a.end)))
