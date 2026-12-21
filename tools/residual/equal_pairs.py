"""Matched equality interventions on sealed dense checkpoints. First token only."""

import csv
import json
import sys
from pathlib import Path

from .call_choice import ASSISTANT, EOM, USER, require


def quartet(a, b):
    require(
        len(a) == len(b) and sum(i != j for i, j in zip(a, b)) == 1,
        "Expected one substitution",
    )
    return [(a, a), (a, b), (b, a), (b, b)]


def measure(picks, margins):
    require(len(picks) == len(margins) == 4, "Bad group")
    right = [x == ord(y) for x, y in zip(picks, "ynny")]
    return [
        sum(right),
        int(all(right)),
        picks.count(121),
        picks.count(110),
        (margins[0] + margins[3] - margins[1] - margins[2]) / 2,
        min(margins[0], margins[3]) - max(margins[1], margins[2]),
        *margins,
    ]


def cases(panel):
    for skill, (ids, mask) in panel.values():
        if skill != "equal":
            continue
        end = ids.index(EOM, ids.index(USER))
        title, a, b, tail = ids[ids.index(USER) + 1 : end].decode().split("\n")
        require(
            not tail and ids[end + 1] == ASSISTANT and mask[end + 2], "Bad boundary"
        )
        if a == b:
            continue
        rows = [
            ids[: ids.index(USER) + 1]
            + f"{title}\n{x}\n{y}\n".encode()
            + bytes([EOM, ASSISTANT])
            for x, y in quartet(a, b)
        ]
        require(ids.startswith(rows[1] + b"no"), "Bad label")
        yield len(a), next(i for i in range(len(a)) if a[i] != b[i]), rows


def run(bank, root, n):
    import torch

    from sss.suites.ascii_school.attention import validation
    from sss_integration.ascii_head_screen import PIN
    from tools.residual.needle_move import (
        file_sha256,
        identity,
        load_checkpoint,
        new_model,
    )

    torch.set_num_threads(2)
    require(file_sha256(bank / "manifest.json") == PIN, "Bank changed")
    batch = list(cases(validation(bank)))
    require(len(batch) == 16, "Wrong group count")
    pins = json.loads(
        (
            Path(__file__).resolve().parents[2] / f"docs/residual/dense{n}/sources.json"
        ).read_text()
    )
    require([p["seed"] for p in pins] == [4201, 4202, 4203], "Bad seeds")
    for p in pins:
        seed = p["seed"]
        path = root / f"dense-{seed}-{n}-v1" / "slot0.pt"
        require(file_sha256(path) == p["checkpoint"], "Bad checkpoint")
        net = new_model(seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        net.load_state_dict(load_checkpoint(path)["weights"])
        require(identity(net) == p["candidate"], "Bad model")
        for j, (length, pos, rows) in enumerate(batch):
            logits = net(torch.tensor([list(r) for r in rows]))[:, -1]
            require(torch.isfinite(logits).all(), "Invalid logits")
            yield [
                n,
                seed,
                j,
                length,
                pos,
                *measure(
                    logits.argmax(-1).tolist(),
                    (logits[:, 121] - logits[:, 110]).tolist(),
                ),
            ]


if __name__ == "__main__":
    data = list(run(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])))
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "round",
            "seed",
            "group",
            "length",
            "position",
            "correct",
            "all_four",
            "yes",
            "no",
            "match_margin",
            "separation",
            "aa",
            "ab",
            "ba",
            "bb",
        ]
    )
    w.writerows(data)


def oracle(margins):
    """Independent in-sample bounds for one model. Never use to select training."""
    require(len(margins) > 0 and all(len(m) == 4 for m in margins), "Bad panel")
    thresholds = [float("-inf")] + [v for m in margins for v in m]
    groups = max(
        sum(max(ab, ba) <= t < min(aa, bb) for aa, ab, ba, bb in margins)
        for t in thresholds
    )
    answers = max(
        sum((v > t) == (i in (0, 3)) for m in margins for i, v in enumerate(m))
        for t in thresholds
    )
    return groups, answers
