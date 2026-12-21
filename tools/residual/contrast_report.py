"""Compare only committed same-parent, same-lesson contrast trials."""

import csv
import sys
from pathlib import Path
from statistics import mean

from sss.records import digest
from sss_integration.ascii_head_screen import LATE, committed, identity, read, require
from sss_integration.ascii_recurrent import new_model


def rows(root):
    for seed in (4201, 4202, 4203):
        matched = set()
        for arm in "AMN":
            path = root / f"{seed}-{arm}"
            c = read(path / "config.json")
            require(
                c["seed"] == seed and c["arm"] == arm and c["parent"] == LATE[seed],
                "Wrong treatment",
            )
            state, h = committed(path, c)
            require(
                len(h) == 3
                and state["meta"]["candidate"]["candidate_sha256"]
                == h[-1]["training"]["candidate_sha256"],
                "Incomplete history",
            )
            matched.add(
                digest(
                    [
                        {k: v for k, v in c.items() if k != "arm"},
                        h[0]["passed"],
                        [r["fresh_digest"] for r in h],
                        [r["training"]["selection"] for r in h[1:]],
                    ]
                )
            )
            net = new_model(seed)
            net.load_state_dict(state["weights"])
            require(
                identity(net) == h[-1]["training"]["candidate_sha256"], "Wrong weights"
            )
            del net
            del state
            for i, r in enumerate(h):
                t = r["lookup"]["tables"]
                require(
                    len(t) == 48 and len(r["passed"]) == r["exact"],
                    "Missing observations",
                )
                train = r.get("training", {})
                yield {
                    "seed": seed,
                    "arm": arm,
                    "trial": i,
                    "whole": sum(x["exact"] for x in t),
                    "first": sum(x["first"] for x in t),
                    "constant": sum(x["distinct"] == 1 for x in t),
                    "all_six": sum(x["exact"] == 6 for x in t),
                    "shift": mean(x["shift"] for x in t),
                    "fresh": r["fresh"],
                    "frozen": r["exact"],
                    "lost": len(set(h[0]["passed"]) - set(r["passed"])),
                    "train_seconds": train.get("seconds"),
                    "eval_seconds": r["evaluation_seconds"],
                    "peak": r.get("peak"),
                    "aux_ce": train.get("auxiliary_ce"),
                }
        require(len(matched) == 1, "Unpaired runs")


if __name__ == "__main__":
    data = list(rows(Path(sys.argv[1])))
    writer = csv.DictWriter(sys.stdout, list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
