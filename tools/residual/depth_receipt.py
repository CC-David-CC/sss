"""Verify the completed depth pilot and export aggregates from three private runs."""

import argparse
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.residual_report import require
from sss_integration.ascii_school_cuda import load_checkpoint


def report(root, seed, end, *, prefix="p4", arms=((1, 1), (2, 1), (2, 2)), peak=None,
           nested=False):
    pair = {}
    records = []
    for t, k in arms:
        folder = root / str(seed) / f"t{t}k{k}" if nested else root / f"{prefix}-{seed}-{t}-{k}"

        def read(key, folder=folder):
            return json.loads((folder / key).read_bytes())

        head = read("head.json")
        require(head["slot"] == "slot" + str(end % 2), "Unexpected final slot")
        path = folder / (head["slot"] + ".pt")
        packet = load_checkpoint(path)
        meta = packet["meta"]
        boot = read("baseline.json")
        require(
            meta["contract"] == boot["contract"]
            and meta["round"] == end
            and meta["step"] == 64 * end
            and digest(meta) == head["digest"],
            "Checkpoint mismatch",
        )
        spec = meta["depth_screen"]
        require(
            spec.get("peak_lr")
            == meta.get("start_rate")
            == boot.get("start_rate")
            == peak,
            "Mismatched peak rate",
        )
        require(
            (spec["forward"], spec["backward"]) == (t, k)
            and spec["precision"] == "fp32",
            "Wrong treatment",
        )
        old = set(boot["passed"])
        rows = []
        for i in range(1, end + 1):
            r = read(f"r{i:06d}/assessment.json")
            train = read(f"r{i:06d}/training.json")
            scores = r["row"]
            require(
                train["selection"] == digest(r["selection"])
                and train["steps"] == 64
                and train["examples"] == 2048,
                "Invalid training selection",
            )
            paired = digest(
                [
                    boot["initial"],
                    train["selection"],
                    sorted(r["fresh"]),
                    sorted(r["familiar"]),
                    scores["tokens"],
                ]
            )
            require(
                pair.setdefault(i, paired) == paired,
                "Unmatched starting state or items",
            )
            hits = set(r["passed"])
            require(
                (len(hits), len(old & hits), len(hits - old), len(old - hits))
                == tuple(scores[x] for x in ["exact", "retained", "gained", "lost"]),
                "Invalid transition counts",
            )
            old = hits
            skills = {
                name: {
                    "exact": s["passed"],
                    "frozen": s["total"],
                    "fresh": sum(
                        ok for sk, ok in r["fresh"].values() if "ascii." + sk == name
                    ),
                    "total": sum(
                        1 for sk, _ in r["fresh"].values() if "ascii." + sk == name
                    ),
                }
                for name, s in r["scores"].items()
            }
            require(
                len(skills) == 21
                and len(r["fresh"]) == len(r["familiar"]) == 168
                and all(s["total"] == 8 for s in skills.values())
                and all(
                    sum(s[x] for s in skills.values()) == v
                    for x, v in [
                        ("fresh", scores["fresh"]),
                        ("exact", len(hits)),
                        ("frozen", 675),
                    ]
                ),
                "Skill totals do not reconcile",
            )
            rows.append(
                dict(
                    **scores,
                    skills=skills,
                    paired=paired,
                    candidate=train["candidate_sha256"],
                )
            )
        require(
            meta["candidate"]["candidate_sha256"] == rows[-1]["candidate"]
            and old == set(meta["passed"])
            and head == read("head.json"),
            "Final identity changed",
        )
        records.append(
            {
                "seed": seed,
                "initial": boot["initial"],
                "depth": spec,
                "checkpoint": file_sha256(path),
                "rounds": rows,
            }
        )
        del packet
    return records


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--seed", type=int, default=4201)
    p.add_argument("--end", type=int, default=3)
    args = p.parse_args()
    rows = report(args.root, args.seed, args.end)
    with args.output.open("x") as f:
        f.write(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    for r in rows:
        print(r["depth"], [(x["exact"], x["fresh"], x["lost"]) for x in r["rounds"]])
