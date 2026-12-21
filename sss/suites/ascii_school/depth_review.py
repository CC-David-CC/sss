"""Match only complete, independently verified depth screens for the early comparison."""

import json
from pathlib import Path

from . import SKILLS
from .residual_report import HASH, require

ARMS = ((1, 1), (2, 1), (2, 2))


def validate(runs):
    require(len(runs) == 9, "Incomplete depth run set")
    matched = {}
    configs = [(s, t, k) for s in (4201, 4202, 4203) for t, k in ARMS]
    for expected, run in zip(configs, runs, strict=True):
        seed = run["seed"]
        t, k = run["depth"]["forward"], run["depth"]["backward"]
        key = seed, t, k
        require(
            key == expected and key not in matched,
            "Missing, reordered or duplicate configuration",
        )
        require(
            run["depth"]["device"] == "Tesla P4"
            and run["depth"]["precision"] == "fp32"
            and run["depth"]["physical"] == 8
            and run["depth"]["input"] == "add at every pass"
            and all(HASH.fullmatch(run[k]) for k in ("initial", "checkpoint")),
            "Mismatched device or layout",
        )
        rows = run["rounds"]
        require([x["round"] for x in rows] == [1, 2, 3], "Need all three rounds")
        last = 0
        for row in rows:
            require(
                row["qualified"] is False
                and all(HASH.fullmatch(row[k]) for k in ("candidate", "paired"))
                and all(
                    type(row[f]) is int and row[f] >= 0
                    for f in ("lost", "gained", "retained")
                )
                and row["exact"] == row["retained"] + row["gained"]
                and last == row["lost"] + row["retained"],
                "Invalid item transitions",
            )
            require(
                set(row["skills"]) == {"ascii." + s for s in SKILLS}
                and all(
                    0 <= v["fresh"] <= v["total"] == 8
                    and 0 <= v["exact"] <= v["frozen"]
                    for v in row["skills"].values()
                ),
                "Missing skill or invalid score",
            )
            for field, total in (
                ("exact", row["exact"]),
                ("fresh", row["fresh"]),
                ("total", 168),
                ("frozen", 675),
            ):
                require(
                    sum(r[field] for r in row["skills"].values()) == total,
                    "Incorrect numerator or denominator",
                )
            last = row["exact"]
        require(
            run["transfer"]["parent"] == run["checkpoint"]
            and run["transfer"]["spec"] == run["depth"]
            and run["transfer"]["seed"] == seed,
            "Probe used different model",
        )
        checks = run["transfer"]["probes"]
        require([r["loops"] for r in checks] == [1, 2, 4], "Incomplete inference views")
        for check in checks:
            require(
                check["keys"]["total"] == 36
                and check["keys"]["comparisons"] == 30
                and set(check["chains"])
                == {str(n) for n in (1, 2, 4, 5, 8, 16, 32, 64, 128)}
                and all(r["total"] == 2 for r in check["chains"].values())
                and all(
                    0 <= r["exact"] <= r["first"] <= r["total"]
                    and 0 <= r["changed"] <= r["comparisons"]
                    for r in [check["keys"], *check["chains"].values()]
                ),
                "Incorrect diagnostic bank",
            )
        matched[key] = (run["initial"], [(r["paired"], r["tokens"]) for r in rows])
    for (seed, _, _), match in matched.items():
        require(match == matched[seed, 1, 1], "Mismatched lesson order or parent")
    return runs


def combine(folder):
    out = []
    for seed in (4201, 4202, 4203):
        records = json.loads((folder / f"pilot{seed}.json").read_bytes())
        for i, r in enumerate(records):
            r["transfer"] = json.loads(
                (folder / f"probes{seed}-{i}-b.json").read_bytes()
            )
            out.append(r)
    return validate(out)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    runs = combine(args.folder)
    with args.output.open("x") as f:
        f.write(json.dumps(runs, indent=2, allow_nan=False) + "\n")
