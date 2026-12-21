"""Paired retrieval contrasts on committed continuation rounds."""

import csv
import sys
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.exercises import memory
from sss.suites.ascii_school.residual_report import read, require

from .needle_split import tally


def contrast(left, right, positions):
    require(left.keys() == right.keys() and len(left) == 168, "Unmatched panels")
    for k, (skill, ok) in left.items():
        require(
            right[k][0] == skill and type(ok) is bool and type(right[k][1]) is bool,
            "Mismatched labels",
        )
    keys = [k for k, v in left.items() if v[0] == "needle"]
    require(len(keys) == 8, "Unexpected needle count")
    result = {}
    for name, group in (("control", left), ("query", right)):
        counts = tally({k: group[k][1] for k in keys}, positions)
        result[name + "_other"] = sum(ok for s, ok in group.values() if s != "needle")
        for kind in ("present", "absent"):
            result[kind] = counts[kind]
            result[name + "_" + kind] = counts[kind + "_correct"]
    result["recovered"] = sum(not left[k][1] and right[k][1] for k in keys)
    result["lost"] = sum(left[k][1] and not right[k][1] for k in keys)
    return result


def report(bank, root, seed, end):
    require(end in (769, 784) and seed in (4201, 4202, 4203), "Unknown study cell")
    manifest = read(bank / "manifest.json")
    for mode in ("control", "query"):
        require(
            read(root / f"{seed}-{mode}" / "head.json")["slot"] == f"slot{end % 2}",
            "Wrong commit",
        )
    for n in range(769, end + 1):
        a, b = [
            read(root / f"{seed}-{mode}" / f"r{n:06d}" / "assessment.json")
            for mode in ("control", "query")
        ]
        require(
            a["row"]["round"] == b["row"]["round"] == n
            and a["row"]["tokens"] == b["row"]["tokens"],
            "Different budgets",
        )
        positions = {
            r["id"]: r["position"]
            for r in memory(
                512, 5, digest([manifest, n, "fresh-v1"]) + "/practice/needle"
            )
        }
        diff = contrast(a["fresh"], b["fresh"], positions)
        yield dict(
            seed=seed,
            round=n,
            **diff,
            **{
                name + "_" + k: data["row"][k]
                for name, data in (("control", a), ("query", b))
                for k in (
                    "fresh",
                    "exact",
                    "lost",
                    "retained",
                    "gained",
                    "train_loss",
                    "validation_loss",
                    "fresh_loss",
                    "seconds",
                    "tokens",
                    "training_tps",
                    "decode_tps",
                    "peak",
                )
            },
        )


if __name__ == "__main__":
    from .needle_match import main

    main(*sys.argv[1:5])
    bank, root, seed, end, destination = sys.argv[1:]
    rows = list(report(Path(bank), Path(root), int(seed), int(end)))
    with Path(destination).open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
