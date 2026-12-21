"""Matched complete graph revisions at all three path depths. Development only."""

import csv
import json
import sys
from pathlib import Path

import torch

from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.exercises import group
from sss.suites.ascii_school.school import verify
from sss_integration.ascii_recurrent import repeated

from .needle_move import (
    file_sha256,
    identity,
    load_checkpoint,
    materialize,
    new_model,
    require,
)


def panel():
    seen = set()
    for n in range(4):
        for depth in (1, 2, 3):
            rows = list(group("sss-dev-path-depth-v1", 3 * n + depth - 1, depth))
            labels = [text(x["items"][-1]) for x in rows]
            require(
                len(rows) == 8
                and len(set(labels)) == 4
                and all(a != b for a, b in zip(labels[:4], labels[4:], strict=True)),
                "Broken intervention",
            )
            require(
                labels.count("LOOP") == labels.count("MISSING") == 2, "Bad baseline"
            )
            for r in rows:
                require(
                    r["id"] not in seen and r["hops"] == depth,
                    "Duplicate or wrong depth",
                )
                seen.add(r["id"])
            yield n, depth, labels, [verify(r) for r in rows]


@torch.no_grad()
def score(root):
    torch.set_num_threads(1)
    pins = json.loads(Path("docs/residual/dense2048/sources.json").read_bytes())
    require([p["seed"] for p in pins] == [4201, 4202, 4203], "Missing seed")
    for p in pins:
        s = p["seed"]
        f = root / f"dense-{s}-2048-v1/slot0.pt"
        require(file_sha256(f) == p["checkpoint"], "Bad checkpoint")
        net = new_model(s).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        net.load_state_dict(load_checkpoint(f)["weights"])
        require(identity(net) == p["candidate"], "Bad weights")
        for n, d, labels, batch in panel():
            x, y = materialize(batch, "cpu")
            logits = repeated(net, x, 1, 1)
            require(
                torch.isfinite(logits).all() and (y != -100).any(1).all(),
                "Invalid output",
            )
            hit = ((logits.argmax(-1) == y) | (y == -100)).all(1).tolist()
            yield {
                "seed": s,
                "graph": n,
                "hops": d,
                "correct": sum(hit),
                "values": sum(
                    ok
                    for ok, label in zip(hit, labels, strict=True)
                    if label not in ("LOOP", "MISSING")
                ),
                "both": sum(a and b for a, b in zip(hit[:4], hit[4:], strict=True)),
            }
        require(identity(net) == p["candidate"], "Changed weights")


if __name__ == "__main__":
    rows = list(score(Path(sys.argv[1])))
    w = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
