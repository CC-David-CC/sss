"""Audit one sealed precision stage against its published two-round ancestor."""

import argparse
import json
from pathlib import Path
from statistics import mean

import torch

from sss.records import digest
from sss.suites.ascii_school.precision_path import (
    RATE,
    SEEDS,
    bits,
    chain,
    changes,
    check_head,
    validate_meta,
)
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_precision_path import root_proof
from sss_integration.ascii_school_cuda import load_checkpoint

from .path_receipt import snapshot
from .scratch_receipt import verify_state

DOC = Path(__file__).resolve().parents[2] / "docs/residual/fixture-v1"


def reconcile(a, t, prior, tokens, n, c):
    r = a["row"]
    p = a["path"]
    delta = changes(prior, a["passed"])
    require(
        r["round"] == n
        and r["tokens"] == tokens + t["tokens"]
        and all(r[k] == v for k, v in delta.items())
        and r["exact"] == len(a["passed"])
        and sum(x["passed"] for x in a["scores"].values()) == r["exact"]
        and len(a["scores"]) == 21
        and sum(x["total"] for x in a["scores"].values()) == 675,
        "Invalid transition",
    )
    require(
        p["contract"] == digest(c)
        and p["bits"] == bits(c["arm"], n)
        and t["selection"] == digest(a["selection"])
        and len(a["selection"]) == t["examples"] == 2048
        and t["steps"] == 64
        and bool(p["boundary"]) == (n % 16 == 1),
        "Invalid stage",
    )
    for panel in ("fresh", "familiar"):
        require(
            len(a[panel]) == 168 and sum(v[1] for v in a[panel].values()) == r[panel],
            "Panel mismatch",
        )
    return digest(
        [
            p["inputs"],
            t["selection"],
            t["tokens"],
            t["labels"],
            sorted(a["fresh"]),
            sorted(a["familiar"]),
        ]
    )


def audit(root, seed, arm, end):
    name = f"{seed}-{arm}-quarter-q4"
    old = root / "transfer-v2-258" / name
    d = root / f"transfer-v2-{end}" / name
    (ref,) = [
        r
        for r in read(DOC / f"rate-{arm}-v1.json")["runs"]
        if r["seed"] == seed and r["treatment"] == name[5:]
    ]
    c = ref["config"]
    proof = root_proof(root / f"q1-sum4-{seed}-256-v1", seed)
    require(
        c["parent"] == proof["checkpoint"]
        and snapshot(old) == ref["archive"]
        and chain(d, digest(c), 258) == chain(old, digest(c), 258),
        "Wrong ancestor",
    )
    sig = snapshot(d)
    h = check_head(d, c)
    require(h["round"] == end, "Incomplete stage")
    state = load_checkpoint(d / (h["slot"] + ".pt"))
    meta = state["meta"]
    validate_meta(d, h, meta, c)
    width = bits(arm, end)
    require(
        state["q4"].get("rule") == (c["q2_rule"] if width == 2 else None),
        "Wrong rounding",
    )
    verify_state(state, f"q{width}-sum4", seed, meta, rate=RATE)
    prev = read(d / "baseline.json")["replayed"]
    tokens = read(root / f"q1-sum4-{seed}-256-v1/r000256/assessment.json")["row"][
        "tokens"
    ]
    rows = []
    stable = None
    for n in range(257, end + 1):
        folder = d / f"r{n:06d}"
        a = read(folder / "assessment.json")
        t = read(folder / "training.json")
        match = reconcile(a, t, prev, tokens, n, c)
        prev = a["passed"]
        tokens = a["row"]["tokens"]
        if n > end - 16:
            stable = set(prev) if stable is None else stable.intersection(prev)
            rows.append(
                dict(
                    **a["row"],
                    matched_inputs=match,
                    candidate=t["candidate_sha256"],
                    skills=a["scores"],
                    movement=a["path"]["movement"],
                )
            )
    require(
        prev == meta["passed"]
        and tokens == meta["tokens"]
        and meta["candidate"]["candidate_sha256"] == t["candidate_sha256"]
        and snapshot(d) == sig,
        "Invalid endpoint",
    )
    return {
        "seed": seed,
        "arm": arm,
        "end": end,
        "config": c,
        "archive": sig,
        "checkpoint": h["sha256"],
        "stable": len(stable),
        "means": {
            k: mean(x[k] for x in rows)
            for k in (
                "exact",
                "fresh",
                "lost",
                "gained",
                "validation_loss",
                "train_loss",
            )
        },
        "rounds": rows,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("arm", choices=("stay", "jump", "ladder"))
    p.add_argument("end", type=int, choices=(272, 288, 304))
    p.add_argument("output", type=Path)
    a = p.parse_args()
    torch.set_num_threads(1)
    data = audit(a.archive, a.seed, a.arm, a.end)
    print(data["means"], data["stable"], data["rounds"][-1]["exact"])
    with a.output.open("x") as f:
        json.dump(data, f, sort_keys=True, allow_nan=False)
