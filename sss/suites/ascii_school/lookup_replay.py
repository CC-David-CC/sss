"""Compare complete paired table panels without exposing input or target records."""

import json
from math import isfinite
from random import Random
from statistics import mean

from sss.records import digest

from .residual_report import HASH, require

PINS = {
    "4201-32": "99824cecce4e94181de6f5544e8880c5c09866fb7a8e1da09bc11cfd02570f23",
    "4202-32": "ab05b073434190eab02a47f0802ae7d23977b312283e9fabc1abff0500b45568",
    "4201-128": "e9c762c4dbb70e8ad1a70d3b99c1650e097a68e675d5d1d120774ba375f6b238",
    "4202-128": "53eddb7c5af88657a63f1a54d5be251e25bd5e826f233adc01ffa5bd1921469a",
    "4203-128": "9d56ce86c89fbd54c92cca126a6eece426e2f9a15f7f00a2be3e8dabab470bd6",
}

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


def oracle(group, width=6, rotation=0):
    """Re-read keys and values independently from the generated ASCII table."""
    queries = []
    tables = set()
    initials = set()
    for data, mask in group:
        offset = mask.index(1)
        body = data[:offset].split(b"Read the value next to ")[-1]
        query, lines = body.split(b". Give it exactly.\n")
        table = lines[:-2]
        pairs = dict(x.split(b"=", 1) for x in table.splitlines())
        if (
            len(pairs) != 6
            or query not in pairs
            or pairs[query] != data[offset:-1]
            or len(pairs[query]) != width
            or list(pairs)[(len(queries) - rotation) % 6] != query
        ):
            raise ValueError("Invalid table or expected value")
        queries.append(query)
        tables.add(table)
        initials.add(data[offset])
    if (
        len(queries) != 6
        or len(set(queries)) != 6
        or len(tables) != 1
        or len(initials) != 6
    ):
        raise ValueError(
            "Need all six distinct keys and initial characters from one table"
        )
    return digest([q.hex() for q in queries] + [tables.pop().hex()])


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


def review(data):
    models = data["models"]
    expected = [(seed, n, t) for seed, n in CELLS for t in (False, True)]
    require(
        len(models) == len(expected) and len({r["bank"] for r in models}) == 1,
        "Incomplete table study",
    )
    for r, (seed, n, t) in zip(models, expected, strict=True):
        require(
            r["tool"] is t
            and (r["seed"], r["round"]) == (seed, n)
            and r["checkpoint"] == PINS[f"{seed}-{n}"]
            and HASH.fullmatch(r["bank"])
            and HASH.fullmatch(r["candidate"])
            and isfinite(r["seconds"])
            and r["seconds"] > 0,
            "Unexpected table cohort",
        )
        require(
            all(
                type(r[f]) is int
                for f in (
                    "first",
                    "exact",
                    "all_exact",
                    "all_first",
                    "constant",
                    "changed",
                )
            )
            and 0 <= r["exact"] <= r["first"] <= 288 - 5 * r["constant"]
            and 0 <= r["all_exact"] <= r["all_first"] <= 48 - r["constant"] <= 48
            and 6 * r["all_exact"] <= r["exact"]
            and 6 * r["all_first"] <= r["first"]
            and 5 * (48 - r["constant"]) <= r["changed"] <= 15 * (48 - r["constant"])
            and 1 <= r["distinct"] <= 6
            and 0 <= r["correct_p"] <= 1
            and -0.2000001 <= r["shift"] <= r["correct_p"] + 1e-9,
            "Invalid table totals",
        )
    for left, right in zip(models[::2], models[1::2], strict=True):
        require(
            left["candidate"] == right["candidate"],
            "Different model for schema conditions",
        )
    pairs = data["paired"]
    require(len(pairs) == len(FIELDS) * 2, "Missing paired effect")
    for r, (tool, k) in zip(
        pairs, [(t, k) for t in (False, True) for k in FIELDS], strict=True
    ):
        require(
            r["tool"] is tool
            and r["field"] == k
            and isfinite(r["low"])
            and isfinite(r["high"])
            and r["low"] <= r["high"],
            "Invalid interval",
        )
        selected = [
            m for m in models if m["seed"] in (4201, 4202) and m["tool"] == tool
        ]
        diff = mean(m[k] for m in selected if m["round"] == 128) - mean(
            m[k] for m in selected if m["round"] == 32
        )
        scale = 1 if k in ("shift", "correct_p", "distinct") else 48
        require(abs(diff / scale - r["mean"]) < 1e-9, "Incorrect paired mean")
    return data
