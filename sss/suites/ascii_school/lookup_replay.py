"""Compare complete paired table panels without exposing input or target records."""

import json
from math import isfinite
from random import Random
from statistics import mean

from sss.records import digest

from .residual_report import HASH, require

CELLS = ((4201, 32), (4202, 32), (4201, 128), (4202, 128), (4203, 128))
FIELDS = (
    "constant",
    "all_first",
    "all_exact",
    "distinct",
    "changed",
    "first",
    "exact",
    "correct_p",
    "shift",
)


def verify_measurement(row):
    for k in ("distinct", "changed", "first", "exact"):
        require(type(row[k]) is int, "Non-integral counts")
    n = row["distinct"]
    # The possible pair differences are restricted by partitions of six keys.
    possible = {1: {0}, 2: {5, 8, 9}, 3: {9, 11, 12}, 4: {12, 13}, 5: {14}, 6: {15}}
    require(
        n in possible
        and row["changed"] in possible[n]
        and 0 <= row["exact"] <= row["first"] <= n,
        "Inconsistent key predictions",
    )
    require(
        0 <= row["correct_p"] <= 1
        and -0.2 - 1e-12 <= row["shift"] <= row["correct_p"] + 1e-12,
        "Invalid probability",
    )
    return dict(
        constant=int(n == 1),
        all_first=int(row["first"] == 6),
        all_exact=int(row["exact"] == 6),
        **{key: row[key] for key in FIELDS[3:]},
    )


def paired_interval(deltas):
    """Percentile interval resampling tables, conditional on two paired seeds."""
    require(
        len(deltas) == 48 and all(isfinite(x) for x in deltas), "Expected all tables"
    )
    rng = Random(524128)
    boot = sorted(sum(rng.choices(deltas, k=48)) / 48 for _ in range(4000))
    return {"mean": mean(deltas), "low": boot[99], "high": boot[3899]}


def aggregate(folder, pins):
    rows = {}
    tables = None
    models = []
    for seed, n in CELLS:
        name = f"{seed}-{n}"
        data = json.loads((folder / (name + ".json")).read_bytes())
        require(
            data["checkpoint"] == pins[name]
            and (data["seed"], data["round"]) == (seed, n)
            and HASH.fullmatch(data["candidate"])
            and len(data["rows"]) == 96,
            "Missing or unverified checkpoint",
        )
        current = []
        for i, r in enumerate(data["rows"]):
            require(
                r["index"] == i // 2
                and r["tool"] is bool(i % 2)
                and HASH.fullmatch(r["table"]),
                "Wrong schema or table",
            )
            current.append(r["table"])
            rows[seed, n, r["tool"], i // 2] = verify_measurement(r)
        require(
            current[::2] == current[1::2]
            and len(set(current)) == 48
            and (tables is None or current == tables),
            "Mismatched tables",
        )
        tables = current
        for tool in (False, True):
            panel = [rows[seed, n, tool, i] for i in range(48)]
            models.append(
                dict(
                    seed=seed,
                    round=n,
                    tool=tool,
                    checkpoint=pins[name],
                    candidate=data["candidate"],
                    bank=digest(current[::2]),
                    seconds=data["seconds"],
                    **{
                        k: (
                            sum
                            if k
                            in (
                                "first",
                                "exact",
                                "changed",
                                "constant",
                                "all_first",
                                "all_exact",
                            )
                            else mean
                        )(x[k] for x in panel)
                        for k in FIELDS
                    },
                )
            )
    paired = []
    for tool in (False, True):
        for field in FIELDS:
            changes = [
                mean(
                    rows[s, 128, tool, i][field] - rows[s, 32, tool, i][field]
                    for s in (4201, 4202)
                )
                for i in range(48)
            ]
            paired.append(dict(tool=tool, field=field, **paired_interval(changes)))
    return {"models": models, "paired": paired}
