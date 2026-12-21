"""Reconcile equal-pairs trials with the SSS lesson plan and held-out groups."""

import csv
import sys
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.equal_practice import blocked, from_bank, mix, probes
from sss_integration.ascii_head_screen import (
    LATE,
    PIN,
    committed,
    corpus,
    identity,
    read,
    require,
)
from sss_integration.ascii_recurrent import new_model


def rows(root, bank, replay=False, block=False):
    planned, _, _, frozen, panels = corpus(bank)
    ids = [k for k, _ in probes()]
    for seed in (4201, 4202, 4203):
        keys = set()
        source = (
            from_bank(bank, planned, seed, set(frozen).union(*panels))
            if replay
            else planned
        )
        if block:
            source = blocked(source, seed)
        for arm in "PS":
            path = root / f"{seed}-{arm}"
            cfg = read(path / "config.json")
            require(
                cfg["seed"] == seed
                and cfg["arm"] == arm
                and cfg["parent"] == LATE[seed]
                and cfg["bank"] == PIN
                and cfg["rate"] == 0.0001375
                and cfg["steps"] == cfg["batch"] == 24,
                "Bad plan",
            )
            require(
                cfg.get("replay")
                == ("blocked5-v1" if block else "other20-v1" if replay else None),
                "Wrong replay",
            )
            batches = mix(source, arm, seed, set(frozen).union(*panels))
            require(
                cfg["lessons"]
                == [
                    digest([[e["lesson_id"], e["mask"].hex()] for e in b])
                    for b in batches
                ],
                "Changed lessons",
            )
            state, h = committed(path, cfg)
            require(len(h) == 3, "Incomplete")
            net = new_model(seed)
            net.load_state_dict(state["weights"])
            require(
                identity(net) == h[-1]["training"]["candidate_sha256"], "Wrong weights"
            )
            del net, state
            keys.add(
                digest(
                    [
                        {k: v for k, v in cfg.items() if k not in ("arm", "lessons")},
                        h[0]["passed"],
                        h[0]["equality"]["passed"],
                        [r["fresh_digest"] for r in h],
                    ]
                )
            )
            elapsed = 0
            for i, r in enumerate(h):
                e = r["equality"]
                hits = set(e["passed"])
                require(
                    e["panel"] == digest(ids)
                    and hits.issubset(ids)
                    and len(hits) == e["exact"] == len(e["passed"])
                    and e["complete"]
                    == sum(hits.issuperset(ids[j : j + 4]) for j in range(0, 192, 4)),
                    "Invalid group results",
                )
                t = r.get("training", {})
                if i:
                    d = path / f"trial-{i}"
                    require(
                        (d / "state.sha256").read_text().split()
                        == [file_sha256(d / "state.pt"), "state.pt"],
                        "Changed checkpoint",
                    )
                    b = batches[i - 1]
                    require(
                        t["selection"] == digest([x["lesson_id"] for x in b])
                        and t["examples"] == len(b) == 576
                        and t["steps"] == 24
                        and t["tokens"] == sum(len(x["tokens"]) + 1 for x in b)
                        and t["labels"] == sum(sum(x["mask"]) for x in b),
                        "Changed exposure",
                    )
                    elapsed += r["trial_seconds"]
                yield {
                    "seed": seed,
                    "arm": arm,
                    "updates": 24 * i,
                    "groups": e["complete"],
                    "exact": e["exact"],
                    "nll": e["nll"],
                    "fresh": r["fresh"],
                    "other_fresh": r["fresh"] - r["skills"]["equal"]["fresh"],
                    "frozen": r["exact"],
                    "equal_frozen": r["skills"]["equal"]["exact"],
                    "lost": len(set(h[0]["passed"]) - set(r["passed"])),
                    "elapsed": elapsed,
                    "groups_per_1000s": 1000
                    * (e["complete"] - h[0]["equality"]["complete"])
                    / elapsed
                    if elapsed
                    else "",
                    "train_seconds": t.get("seconds"),
                    "peak": r.get("peak"),
                    "candidate": t.get("candidate_sha256"),
                }
        require(len(keys) == 1, "Unmatched baselines")


if __name__ == "__main__":
    require(
        sys.argv[3:] in ([], ["--equal-replay"], ["--equal-replay", "--block-replay"]),
        "Unknown option",
    )
    data = list(
        rows(
            Path(sys.argv[1]),
            Path(sys.argv[2]),
            bool(sys.argv[3:]),
            "--block-replay" in sys.argv[3:],
        )
    )
    w = csv.DictWriter(sys.stdout, list(data[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(data)
