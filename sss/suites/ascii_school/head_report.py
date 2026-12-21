"""Pair only committed, identically exposed attention screens. Core stays CPU independent."""

import math
from statistics import mean

from .attention import ARMS, BATCH, HORIZON, LAYER, RATE, STEPS, WEIGHT, depth
from .displacement import LATE
from .lookup_replay import paired_interval
from .residual_report import HASH, require

REFERENCE = "39b1d3c68ff7dc7647dbd2041c136108091ef64c"
CONTRASTS = ("DA", "DG", "BA", "CA", "ED", "FI", "FH", "IH")


def check_passes(stats, n):
    require(
        set(stats)
        == {
            "entropy",
            "key_ce",
            "key_kl",
            "value_ce",
            "key_mass",
            "value_mass",
            "js",
            "cross_entropy",
        },
        "Missing head measures",
    )
    for name, passes in stats.items():
        require(
            len(passes) == n and all(len(row) == 8 for row in passes),
            "Missing pass or head",
        )
        for row in passes:
            if name in ("js", "cross_entropy"):
                require(
                    all(
                        len(x) == 8 and all(math.isfinite(z) and z >= 0 for z in x)
                        for x in row
                    ),
                    "Invalid matrix",
                )
            else:
                require(
                    all(math.isfinite(z) and z >= -1e-6 for z in row), "Invalid metric"
                )
                if name.endswith("_mass"):
                    require(max(row) <= 1, "Invalid mass")
    for i, matrix in enumerate(stats["js"]):
        for h, row in enumerate(matrix):
            require(
                max(row) <= math.log(2) + 1e-5
                and row[h] < 1e-5
                and all(abs(v - matrix[j][h]) < 1e-5 for j, v in enumerate(row)),
                "Invalid Jensen-Shannon matrix",
            )
            require(
                abs(stats["cross_entropy"][i][h][h] - stats["entropy"][i][h]) < 1e-5,
                "Entropy mismatch",
            )
            require(
                abs(stats["key_ce"][i][h] - stats["key_kl"][i][h] - math.log(2)) < 1e-5,
                "Target entropy mismatch",
            )


def check_counts(rec, old):
    skills = rec["skills"]
    require(
        len(skills) == 21 and sum(r["total"] for r in skills.values()) == 675,
        "Coverage",
    )
    for metric, key in (("exact", "passed"), ("fresh", "fresh_ids")):
        require(
            sum(r[metric] for r in skills.values())
            == rec[metric]
            == len(set(rec[key]))
            == len(rec[key]),
            "Count mismatch",
        )
    a, b = set(old["passed"]), set(rec["passed"])
    for k, v in (("lost", a - b), ("retained", a & b), ("gained", b - a)):
        require(sum(s[k] for s in skills.values()) == len(v), "Wrong transitions")
    for skill, row in skills.items():
        require(
            row["retained"] + row["lost"] == old["skills"][skill]["exact"]
            and row["retained"] + row["gained"] == row["exact"] <= row["total"]
            and 0 <= row["fresh"] <= 8,
            "Skill mismatch",
        )
    tables = rec["lookup"]["tables"]
    require(
        len(tables) == 48
        and all(
            0 <= r["exact"] <= r["first"] <= r["distinct"] <= 6
            and 0 <= r["correct_p"] <= 1
            and set(r["muted"]) == {"1", "2", "7"}
            and all(0 <= x <= 6 for x in r["muted"].values())
            for r in tables
        ),
        "Bad development panel",
    )


def summary(rec, parent, iteration, head_count):
    t = rec["lookup"]["tables"]
    check_passes(rec["lookup"]["passes"], head_count)
    if iteration:
        train = rec["training"]
        require(
            rec["qualified"] is False
            and train["examples"] == STEPS * BATCH
            and train["steps"] == STEPS
            and train["labels"] == STEPS * BATCH * 7
            and rec["iteration"] == iteration
            and HASH.fullmatch(train["candidate_sha256"]),
            "Budget changed",
        )
    current = {k for k in rec["passed"] if k in parent["passed"]}
    return {
        **{k: v for k, v in rec.items() if k not in ("passed", "fresh_ids", "lookup")},
        "retained_from_parent": len(current),
        "heads": rec["lookup"]["passes"],
        "diagnostic": {
            "exact": sum(r["exact"] for r in t),
            "first": sum(r["first"] for r in t),
            "all_six": sum(r["exact"] == 6 for r in t),
            "constant": sum(r["distinct"] == 1 for r in t),
            "p": mean(r["correct_p"] for r in t),
            "advantage": mean(r["shift"] for r in t),
            "muted": {k: sum(r["muted"][k] for r in t) for k in ("1", "2", "7")},
        },
    }


def analyze(records):
    require(set(records) == {(s, a) for s in LATE for a in ARMS}, "Missing seed or arm")
    committed = []
    tables = {}
    common = None
    for seed in LATE:
        baseline = {}
        for arm in ARMS:
            cfg, hist, proof = records[seed, arm]
            n = depth(arm)
            require(
                len(hist) == HORIZON + 1
                and cfg["seed"] == seed
                and cfg["arm"] == arm
                and cfg["parent"] == LATE[seed]
                and cfg["revision"] == REFERENCE
                and cfg["depth"] == n
                and cfg["layer"] == LAYER
                and cfg["rate"] == RATE
                and cfg["batch"] == BATCH
                and cfg["steps"] == STEPS
                and cfg["weight"] == WEIGHT
                and HASH.fullmatch(proof),
                "Wrong treatment",
            )
            match = (
                {
                    k: v
                    for k, v in cfg.items()
                    if k not in ("seed", "arm", "parent", "depth")
                },
                [r["fresh_digest"] for r in hist],
                [
                    [r["training"][k] for k in ("selection", "tokens", "labels")]
                    for r in hist[1:]
                ],
            )
            if common is None:
                common = match
            require(common == match, "Unmatched presentation or system")
            base = [
                hist[0][k] for k in ("passed", "lookup", "fresh_ids", "validation_nll")
            ]
            require(baseline.setdefault(n, base) == base, "Parent changed")
            rows = []
            for i, r in enumerate(hist):
                check_counts(r, hist[max(0, i - 1)])
                if i:
                    require(
                        (r["training"]["auxiliary_ce"] is None) == (arm in "AH"),
                        "Loss mismatch",
                    )
                    require(
                        (r["assignment"] is not None) == (arm == "E"),
                        "Unexpected assignment",
                    )
                    if arm == "E":
                        require(
                            len(r["assignment"]) == 56
                            and abs(sum(r["assignment"]) - 1) < 1e-5,
                            "Assignment",
                        )
                rows.append(summary(r, hist[0], i, n))
            tables[seed, arm] = hist[-1]["lookup"]["tables"]
            committed.append({"config": cfg, "checkpoint": proof, "observations": rows})
    contrasts = {}
    for pair in CONTRASTS:
        a, b = pair
        require(depth(a) == depth(b), "Depth confound")
        delta = [
            [
                t["exact"] - c["exact"]
                for t, c in zip(tables[s, a], tables[s, b], strict=True)
            ]
            for s in LATE
        ]
        contrasts[pair] = {
            "seed_counts": list(map(sum, delta)),
            "pp": paired_interval(
                [100 * mean(row) / 6 for row in zip(*delta, strict=True)]
            ),
        }
    return {
        "seeds": list(LATE),
        "arms": ARMS,
        "contrasts": contrasts,
        "runs": committed,
    }


def link_selectivity(report, rows):
    """Require exact parent, candidate, measured target mass and complete pass coverage."""

    def index(items):
        return {(r["seed"], r["arm"]) for r in items}

    expected = {(s, a) for s in LATE for a in ARMS}
    require(
        index(rows) == expected == index([r["config"] for r in report["runs"]])
        and len(rows) == len(report["runs"]) == len(expected),
        "Incomplete head comparison",
    )
    by_key = {(r["seed"], r["arm"]): r for r in rows}
    for run in report["runs"]:
        cfg = run["config"]
        arm = cfg["arm"]
        replay = by_key[cfg["seed"], arm]
        require(
            cfg["revision"] == REFERENCE
            and cfg["parent"] == LATE[cfg["seed"]]
            and len(run["observations"]) == HORIZON + 1
            and cfg["depth"] == len(replay["passes"]) == depth(arm),
            "Wrong head history",
        )
        final = run["observations"][-1]
        require(
            final["training"]["candidate_sha256"] == replay["candidate"],
            "Wrong replay weights",
        )
        for obs in run["observations"]:
            check_passes(obs["heads"], depth(arm))
        for i, p in enumerate(replay["passes"]):
            for kind in ("key", "value"):
                v = p[kind]
                require(
                    set(v) == {"correct", "all", "advantage", "share", "top"}
                    and all(len(x) == 8 for x in v.values()),
                    "Invalid coverage",
                )
                for j in range(8):
                    correct = v["correct"][j]
                    overall = v["all"][j]
                    require(
                        abs(correct - final["heads"][kind + "_mass"][i][j]) < 1e-6
                        and 0 <= correct <= overall <= 1.00001
                        and 0 <= v["share"][j] <= 1
                        and 0 <= v["top"][j] <= 1
                        and abs(v["advantage"][j] - (correct - (overall - correct) / 5))
                        < 1e-6,
                        "Inconsistent mass or selection",
                    )
    return True
