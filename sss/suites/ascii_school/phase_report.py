"""Compare matched direct Q4 training and whole-round GPU allocation."""

import argparse
import json
from pathlib import Path
from .plateau import read_run
from .update_report import verify

MODES = (
    "q4-direct",
    "q4-serial",
    "q4-grad",
    "q4-moments",
    "q4-both",
    "q4-recompute",
    "q4-stream",
)


def phases(receipt, row):
    train = receipt["peak_bytes"]
    whole = row["peak"]
    evaluation = row.get("evaluation_peak")
    if not 0 < train <= whole or row.get("training_peak", train) != train:
        raise ValueError("Unexpected training allocation")
    if evaluation is not None and (evaluation <= 0 or max(train, evaluation) != whole):
        raise ValueError("Unexpected round allocation")
    return dict(training_bytes=train, evaluation_bytes=evaluation, round_bytes=whole)


def report(root, seed, end):
    if seed not in (4201, 4202, 4203) or not 257 <= end <= 272:
        raise ValueError("Expected matched replay")
    data = []
    by_mode = {}
    for mode in MODES:
        folder = root / mode / str(seed)
        _, rows = read_run(folder, end)
        by_mode[mode] = rows
        verify(by_mode["q4-direct"], rows)
        for row in rows[256:]:
            r = row["round"]
            if (
                mode in ("q4-recompute", "q4-stream")
                and row["candidate"] != by_mode["q4-both"][r - 1]["candidate"]
            ):
                raise ValueError(f"Block replay diverged at {r}")
            receipt = json.loads((folder / f"r{r:06d}" / "training.json").read_bytes())
            data.append(
                dict(
                    seed=seed,
                    mode=mode,
                    **phases(receipt, row),
                    **{
                        k: row[k]
                        for k in (
                            "round",
                            "candidate",
                            "exact",
                            "fresh",
                            "familiar",
                            "retained",
                            "lost",
                            "train_loss",
                            "validation_loss",
                            "tokens",
                            "seconds",
                            "training_tps",
                            "decode_tps",
                        )
                    },
                )
            )
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("end", type=int)
    print(json.dumps(report(**vars(p.parse_args()))))
