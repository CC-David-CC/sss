"""Group uncertainty by the original tables across all matched arms and seeds."""

from statistics import mean

from sss.records import digest

from .displacement import LATE, PARENTS, movement, tables
from .lookup_replay import paired_interval, verify_measurement
from .residual_report import HASH, read, require


def outcomes(r):
    verify_measurement(r)
    chosen, copied = r["chosen"], r["copied"]
    movement(chosen, copied)
    require(
        all(a == b or b == -1 for a, b in zip(chosen, copied, strict=True))
        and sum(i == k for i, k in enumerate(chosen)) == r["first"]
        and sum(i == k for i, k in enumerate(copied)) == r["exact"],
        "Completion and key counts differ",
    )
    wrong = sum(v >= 0 and v != i for i, v in enumerate(copied))
    return {
        "wrong": wrong,
        "exact": r["exact"],
        "first": r["first"],
        "constant": int(r["distinct"] == 1),
        "outside": 6 - r["exact"] - wrong,
        "all_exact": int(r["exact"] == 6),
        "exact_advantage_pp": 100 * (r["exact"] - wrong / 5) / 6,
        "initial_advantage_pp": 100 * r["shift"],
    }


def panel_digest(group):
    prompts = [data[: mask.index(1)] for data, mask in group]
    parts = [
        row.split(b"Read the value next to ")[1].split(b". Give it exactly.\n")
        for row in prompts
    ]
    return digest([q.hex() for q, _ in parts] + [parts[0][1][:-2].hex()])


def summarize(root):
    layout = [(i, w, o, panel_digest(g)) for i, w, o, g in tables()]
    models, tabledata = [], {}
    for seed in PARENTS:
        for n, pins in ((256, PARENTS), (512, LATE)):
            name = f"{seed}-{n}.json"
            data = read(root / f"copy-{seed}" / name)
            legacy = read(root / f"move-{seed}" / name)
            require(
                data["seed"] == seed
                and data["round"] == n
                and data["checkpoint"] == pins[seed]
                and HASH.fullmatch(data["candidate"])
                and len(data["rows"]) == len(layout) == 192
                and all(
                    legacy[k] == data[k]
                    for k in ("seed", "round", "checkpoint", "candidate")
                )
                and legacy["rows"]
                == [
                    {k: v for k, v in r.items() if k != "copied"} for r in data["rows"]
                ],
                "Wrong checkpoint, incomplete panel or failed independent replay",
            )
            obs = {}
            for key, r in zip(layout, data["rows"], strict=True):
                require(
                    (r["index"], r["width"], r["offset"], r["panel"]) == key,
                    "Mismatched table or order",
                )
                obs[key[:3]] = r
            for width in (1, 6):
                t = []
                for index in range(48):
                    x, y = [obs[index, width, off] for off in (0, 3)]
                    a, b = map(outcomes, (x, y))
                    steps = movement(x["chosen"], y["chosen"])
                    copied = movement(x["copied"], y["copied"])
                    v = {k: a[k] + b[k] for k in a}
                    for k in ("exact_advantage_pp", "initial_advantage_pp"):
                        v[k] /= 2
                    t.append({**v, **steps, "copied_right_both": copied["right_both"]})
                tabledata[seed, n, width] = t
                models.append(
                    {
                        "seed": seed,
                        "round": n,
                        "width": width,
                        "candidate": data["candidate"],
                        "checkpoint": pins[seed],
                        "measurement": digest(data),
                        **{
                            k: (mean if k.endswith("_pp") else sum)(r[k] for r in t)
                            for k in t[0]
                        },
                    }
                )
    intervals = []
    for width in (1, 6):
        for metric in ("exact_advantage_pp", "initial_advantage_pp", "exact", "wrong"):

            def values(n, metric=metric, width=width):
                scale = 1 if metric.endswith("_pp") else 100 / 12
                return [
                    mean(
                        tabledata[seed, n, width][i][metric] * scale for seed in PARENTS
                    )
                    for i in range(48)
                ]

            early, late = values(256), values(512)
            intervals.append(
                {
                    "width": width,
                    "metric": metric,
                    "early": paired_interval(early),
                    "late": paired_interval(late),
                    "change": paired_interval(
                        [b - a for a, b in zip(early, late, strict=True)]
                    ),
                }
            )
    return {"bank": digest(layout), "counts": models, "intervals": intervals}


def checked(summary):
    rows = summary["counts"]
    require(
        [(r["seed"], r["round"], r["width"]) for r in rows]
        == [(seed, n, w) for seed in PARENTS for n in (256, 512) for w in (1, 6)],
        "Incomplete row controls",
    )
    for r in rows:
        require(
            r["checkpoint"] == (PARENTS if r["round"] == 256 else LATE)[r["seed"]]
            and r["exact"] + r["wrong"] + r["outside"] == 576
            and min(r["exact"], r["wrong"], r["outside"]) >= 0
            and 0 <= r["copied_right_both"] <= r["right_both"] <= r["same_value"]
            and r["same_value"] + r["same_row"] <= r["both_in_table"] <= 288
            and r["first"] == r["right_both"] * 2 + r["lost"] + r["gained"]
            and 0 <= r["exact"] <= r["first"] <= 576
            and 0 <= r["all_exact"] <= 96 - r["constant"]
            and abs(r["exact_advantage_pp"] - 100 * (r["exact"] - r["wrong"] / 5) / 576)
            < 1e-9,
            "Invalid matched outcomes",
        )
    return summary
