"""CPU audit of sealed paired first-switch and Q2 screen archives. Export aggregates only."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.precision_path import (
    SEEDS,
    bits,
    chain,
    changes,
    check_head,
    plan,
    validate_meta,
)
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_head_screen import PIN
from sss_integration.ascii_precision_path import RATES, root_proof
from sss_integration.ascii_residual import fingerprint
from sss_integration.ascii_school_cuda import load_checkpoint
from sss_integration.ascii_ternary_screen import RULES

from .scratch_receipt import pinned, verify_state

ARMS = ("stay", "ladder", "skip2", "jump")
TRANSFERS = tuple(
    f"{arm}-{rate}-q4"
    for arm in ("jump", "stay", "ladder")
    for rate in ("full", "quarter")
)


def scales(state):
    items = sorted(state["q4"]["codes"].items())
    s = torch.cat([v["scale"].flatten() for k, v in items])
    require(
        s.numel() == 952320 and torch.isfinite(s).all() and (s > 0).all(),
        "Invalid scales",
    )
    return s


def snapshot(root):
    return digest(
        {
            str(f.relative_to(root)): pinned(f)
            for f in sorted(root.rglob("*"))
            if not f.is_dir()
        }
    )


LOW_RATE = ("jump-sixteenth-q4", "stay-sixteenth-q4")


def config_for(c, seed, label, proof):
    require(
        label in ARMS or label in RULES or label in TRANSFERS + LOW_RATE,
        "Unknown treatment",
    )
    arm = label if label in ARMS else "ladder"
    if label in TRANSFERS + LOW_RATE:
        arm, rate, _ = label.split("-")
    want = plan(seed, arm)
    if label in TRANSFERS + LOW_RATE:
        want.update(
            version="q1-transfer-v2",
            q2_rule="nearest-refit" if arm == "ladder" else None,
            rate=RATES[rate],
            diagnostic="paired fresh whole answers at round 258",
        )
    if label in RULES:
        want.update(
            version="q2-screen-v1",
            q2_rule=label,
            outcome="paired fresh whole answers at round 258",
        )
    want.update(bank=PIN, parent=proof["checkpoint"], source=proof["records"])
    require(
        c
        == {
            **want,
            **{k: c[k] for k in ("device", "torch", "policy", "implementation")},
        },
        "Invalid protocol",
    )
    return arm


def point(b):
    return {
        "exact": len(b["passed"]),
        "fresh": len(b["fresh"]),
        "validation_loss": b["validation_loss"],
        "fresh_loss": b["fresh_loss"],
        "candidate": b["candidate"],
    }


def audit(root, seed, label, proof, parent):
    sig = snapshot(root)
    c = read(root / "config.json")
    arm = config_for(c, seed, label, proof)
    head = check_head(root, c)
    require(head["round"] == 258, "Incomplete diagnostic")
    base = read(root / "baseline.json")
    require(
        base["candidate"] == proof["endpoint"]
        and base["config"] == digest(c)
        and base["original"] == parent["meta"]["passed"],
        "Wrong baseline",
    )
    previous = base["replayed"]
    old = scales(parent)
    result = {
        "seed": seed,
        "treatment": label,
        "config": c,
        "archive": sig,
        "original": len(base["original"]),
        "replayed": len(previous),
        "rounds": [],
    }
    paired = [base["replayed"], c["device"], c["policy"], c["torch"]]
    for n in (257, 258):
        width = bits(arm, n)
        packet = root / f"slot{n % 2}.pt"
        sha = pinned(packet)
        require(
            packet.with_suffix(".sha256").read_text().split() == [sha, packet.name],
            "Invalid sidecar",
        )
        state = load_checkpoint(packet)
        meta = state["meta"]
        if n == 258:
            validate_meta(root, head, meta, c)
        require(
            meta["round"] == n
            and meta["step"] == 64 * n
            and meta["contract"] == digest(c)
            and meta["chain"] == chain(root, digest(c), n)
            and meta["bits"] == width
            and state["q4"].get("rule") == c.get("q2_rule"),
            "State mismatch",
        )
        verify_state(state, f"q{width}-sum4", seed, meta, rate=c["rate"])
        d = root / f"r{n:06d}"
        a = read(d / "assessment.json")
        t = read(d / "training.json")
        p = a["path"]
        row = a["row"]
        delta = changes(previous, a["passed"])
        require(
            all(row[k] == v for k, v in delta.items())
            and meta["passed"] == a["passed"]
            and len(meta["passed"]) == row["exact"]
            and row["round"] == n
            and meta["tokens"] == row["tokens"]
            and meta["candidate"]["candidate_sha256"] == t["candidate_sha256"],
            "Wrong answers or transition",
        )
        require(
            p["contract"] == digest(c)
            and p["bits"] == width
            and t["selection"] == digest(a["selection"])
            and len(a["selection"]) == t["examples"] == 2048
            and t["steps"] == 64,
            "Training protocol",
        )
        paired.append(
            [
                p["inputs"],
                t["selection"],
                t["tokens"],
                t["labels"],
                meta["tokens"],
                sorted(a["fresh"]),
                sorted(a["familiar"]),
            ]
        )
        for panel in ("fresh", "familiar"):
            require(
                len(a[panel]) == 168
                and sum(y for skill, y in a[panel].values()) == row[panel],
                "Panel count",
            )
        scores = a["scores"]
        require(
            len(scores) == 21
            and sum(v["total"] for v in scores.values()) == 675
            and sum(v["passed"] for v in scores.values()) == row["exact"],
            "Frozen count",
        )
        if n == 257:
            b = p["boundary"]
            require(
                b["before"]["passed"] == previous
                and b["before"]["candidate"] == proof["endpoint"]
                and b["panel"] == digest(sorted(a["fresh"])),
                "Conversion baseline",
            )
            paired.append(b["before"])
            result.update({k: point(b[k]) for k in ("before", "converted", "first")})
            result.update(conversion=b["movement"], first_change=b["first_movement"])
        else:
            require(not p["boundary"], "Unexpected boundary")
        previous = a["passed"]
        r = scales(state) / old
        q = {k: v for k, v in state["q4"].items() if k != "rule"}
        state_id = fingerprint(
            [q, state["weights"], state["optimizer"], state["rng"], state["cuda_rng"]]
        )
        result["rounds"].append(
            dict(
                **row,
                net=2 * row["exact"] - 675,
                signed=100 * (2 * row["exact"] - 675) / 675,
                reference=changes(base["replayed"], previous),
                sha256=sha,
                checkpoint_bytes=packet.stat().st_size,
                state=state_id,
                answer_digest=digest(
                    [a[k] for k in ("passed", "fresh", "familiar", "scores")]
                ),
                candidate=t["candidate_sha256"],
                skills=scores,
                median_scale=float(r.median()),
                p95_scale=float(r.quantile(0.95)),
                increased=int((r > 1).sum()),
                **{
                    k: p[k]
                    for k in ("movement", "code_bytes", "scale_bytes", "peak_reserved")
                },
            )
        )
    result["matching"] = digest(paired)
    require(snapshot(root) == sig, "Archive changed")
    return result


def verify_pairs(rows, labels):
    require(
        len(rows) == len(labels) and {r["treatment"] for r in rows} == set(labels),
        "Missing treatment",
    )
    require(
        len({r["matching"] for r in rows}) == 1
        and len({r["config"]["parent"] for r in rows}) == 1
        and len({r["seed"] for r in rows}) == 1,
        "Unmatched runs",
    )
    require(len({r["config"]["implementation"] for r in rows}) == 1, "Mixed code")


def same_training(a, b):
    require(
        a["matching"] == b["matching"]
        and all(
            x[k] == y[k]
            for x, y in zip(a["rounds"], b["rounds"], strict=True)
            for k in ("candidate", "answer_digest", "state")
        ),
        "Replay mismatch",
    )


def collect(root, screen=False, rates=False, rate_path=None):
    require(not (screen and rates), "Separate matched studies")
    require(
        rate_path is None or (rates and rate_path in ("jump", "stay", "ladder")),
        "Invalid rate subset",
    )
    dirs = root / "ladder-v1-258"
    data = []
    controls = []
    labels = TRANSFERS if rates else RULES if screen else ARMS
    if rate_path:
        labels = tuple(
            label for label in TRANSFERS if label.startswith(rate_path + "-")
        )
    for seed in SEEDS:
        p = root / f"q1-sum4-{seed}-256-v1"
        proof = root_proof(p, seed)
        parent = load_checkpoint(p / "slot0.pt")
        original = dirs / ("test-full-a" if seed == 4201 else f"{seed}-ladder")
        rows = []
        for label in labels:
            folder = (root / "ternary-v1-258" if screen else dirs) / f"{seed}-{label}"
            if label == "ladder":
                folder = original
            elif rates:
                folder = root / "transfer-v2-258" / f"{seed}-{label}"
            row = audit(folder, seed, label, proof, parent)
            print(
                seed,
                label,
                row["rounds"][-1]["exact"],
                round(row["rounds"][-1]["median_scale"], 5),
                flush=True,
            )
            rows.append(row)
        verify_pairs(rows, labels)
        if rates:
            for row in rows:
                arm, rate, _ = row["treatment"].split("-")
                if rate == "quarter":
                    name = "nearest-refit" if arm == "ladder" else arm
                    base = root / "ternary-v1-258" if arm == "ladder" else dirs
                    control = audit(base / f"{seed}-{name}", seed, name, proof, parent)
                    same_training(control, row)
                    controls.append(control["archive"])
        elif screen or seed == 4201:
            control = audit(
                original if screen else dirs / "test-split-a",
                seed,
                "ladder",
                proof,
                parent,
            )
            same_training(
                control,
                next(
                    row
                    for row in rows
                    if row["treatment"] == ("nearest-max" if screen else "ladder")
                ),
            )
            controls.append(control["archive"])
        data.extend(rows)
    require(
        len({r["config"]["implementation"] for r in data}) == 1, "Mixed implementations"
    )
    return {
        "version": "switch-audit-v1",
        "seeds": SEEDS,
        "checks": controls,
        "runs": data,
    }


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("archive", type=Path)
    args.add_argument("output", type=Path)
    args.add_argument("--screen", action="store_true")
    args.add_argument("--rates", action="store_true")
    args.add_argument("--rate-path", choices=("jump", "stay", "ladder"))
    a = args.parse_args()
    torch.set_num_threads(1)
    results = collect(a.archive, a.screen, a.rates, a.rate_path)
    with a.output.open("x") as f:
        json.dump(results, f, sort_keys=True, allow_nan=False, indent=2)
        f.write("\n")
