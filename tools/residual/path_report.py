"""Verify and export paired path pilots, omitting private item records."""

import csv
import sys
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.path_practice import ARMS, VERSION, lessons
from sss_integration.ascii_head_screen import (
    LATE,
    PIN,
    committed,
    identity,
    new_model,
    read,
    require,
)


def export(root, seed, *, attention=False, rank=False):
    from sss_integration.ascii_path_row import ARMS as ROW_ARMS
    from sss_integration.ascii_path_row import RANK

    attention = attention or rank
    common = None
    refs = {}
    for arm in RANK if rank else ROW_ARMS if attention else ARMS:
        base = root / f"{seed}-{arm}"
        cfg = read(base / "config.json")
        require(
            cfg["arm"] == arm
            and cfg["seed"] == seed
            and cfg["parent"] == LATE[seed]
            and cfg["bank"] == PIN
            and cfg["path_version"] == VERSION
            and cfg["weight"]
            == (
                0.25
                if arm.endswith("_aux")
                or arm in ("row_true", "row_shift", "rank_true", "rank_shift")
                else 0
            ),
            "Config mismatch",
        )
        matched = {
            k: v
            for k, v in cfg.items()
            if k not in ("arm", "addresses", "weight", "lessons")
        }
        if common is None:
            common = matched
        require(
            common == matched and read(base / "head.json")["iteration"] == 2,
            "Incomplete pair",
        )
        state, hist = committed(base, cfg)
        net = new_model(seed)
        net.load_state_dict(state["weights"])
        require(
            identity(net) == hist[-1]["training"]["candidate_sha256"], "Weight mismatch"
        )
        del state, net
        original = set(hist[0]["passed"])
        before = set(hist[0]["paths"]["passed"])
        total = 0
        for i, row in enumerate(hist):
            key = (row["fresh_digest"], hist[0]["passed"], hist[0]["paths"])
            require(refs.setdefault(i, key) == key, "Different baseline or fresh panel")
            now = set(row["passed"])
            paths = set(row["paths"]["passed"])
            counts = row["paths"]["counts"]
            require(
                len(now) == row["exact"]
                and len(paths) == sum(c["exact"] for c in counts),
                "Score mismatch",
            )
            if i:
                tr = row["training"]
                batch, _ = lessons("rename" if attention else arm, i)
                require(
                    tr["selection"] == digest([v["lesson_id"] for v in batch])
                    and tr["steps"] == 24
                    and tr["examples"] == 576
                    and tr["seconds"] > 0
                    and not row["qualified"],
                    "Bad trial",
                )
                require(
                    refs.setdefault(("budget", i), (tr["tokens"], tr["labels"]))
                    == (tr["tokens"], tr["labels"]),
                    "Budget mismatch",
                )
                total += tr["seconds"]
                folder = base / f"trial-{i}"
                sha = file_sha256(folder / "state.pt")
                require(
                    (folder / "state.sha256").read_text().split() == [sha, "state.pt"],
                    "Checkpoint mismatch",
                )
            else:
                tr = {}
                sha = cfg["parent"]
            both = sum(c["both"] for c in counts)
            extra = {}
            if attention:
                probe = row["row_probe"]
                require(
                    len(probe) == 12
                    and {(x["graph"], x["hops"]) for x in probe}
                    == {(g, d) for g in range(4) for d in (1, 2, 3)},
                    "Wrong probe",
                )
                require(
                    all(0 <= x["top"] <= 8 and 0 <= x["mass"] <= 1 for x in probe),
                    "Invalid retrieval",
                )
                extra = {
                    "top": sum(x["top"] for x in probe),
                    "mass": sum(x["mass"] for x in probe) / 12,
                    "candidate": tr.get("candidate_sha256", ""),
                }
            yield {
                **extra,
                "seed": seed,
                "arm": arm,
                "updates": 24 * i,
                "paths": len(paths),
                "both": both,
                "paired_gain_per_s": (
                    both - sum(c["both"] for c in hist[0]["paths"]["counts"])
                )
                / total
                if total
                else "",
                "path_lost": len(before - paths),
                "path_gained": len(paths - before),
                "frozen": len(now),
                "lost": len(original - now),
                "gained": len(now - original),
                "retained": len(now & original),
                "fresh": row["fresh"],
                "seconds": total,
                "train_nll": tr.get("nll", ""),
                "aux_nll": tr.get("row_nll" if attention else "address_nll", ""),
                "fresh_nll": row["fresh_nll"],
                "validation_nll": row["validation_nll"],
                "decode_tps": row["decode_tps"],
                "train_tps": tr.get("tokens_per_second", ""),
                "peak_bytes": row.get("peak", ""),
                "checkpoint": sha,
                "config": digest(cfg),
            }


if __name__ == "__main__":
    require(sys.argv[3:] in ([], ["--attention"], ["--rank"]), "Invalid mode")
    rows = list(
        export(
            Path(sys.argv[1]),
            int(sys.argv[2]),
            attention=bool(sys.argv[3:]),
            rank=sys.argv[3:] == ["--rank"],
        )
    )
    w = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
