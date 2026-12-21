"""Measure reversible single-bit interventions on verified dense scratch pilots."""

import argparse
import json
import tempfile
from pathlib import Path

import torch
import torch.nn.functional as F
from sss.records import digest, file_sha256
from sss.suites.ascii_school.depth_review import validate
from sss.suites.ascii_school.school import School, verify

from .ascii_protection import KEY, Projection, codes
from .ascii_recurrent import budget, new_model, repeated
from .ascii_residual_fixture import immutable_copy
from .ascii_school_cuda import identity, materialize

BANK = "11640f0e2a20f4aaa7096d9aae7b1df73db49c4d618fab740121fcf23cadcef7"


def select(u, mask, scale, gradient, bit, rng):
    """Compare the best predicted decrease to random and low within the same group."""
    if type(bit) is not int or bit not in range(4):
        raise ValueError("Expected Q4 bit index")
    alt = u ^ (1 << bit)
    valid = (alt != 0) & ((mask & (1 << bit)) == 0)
    # Restrict each group to the direction of the training proposal.
    delta = (alt.float() - u.float()) * scale
    effect = gradient.reshape_as(u) * delta
    if not torch.isfinite(effect).all():
        raise ValueError("Nonfinite proposal")
    index = int(effect.masked_fill(~valid, torch.inf).argmin())
    row, col = divmod(index, 32)
    if not valid[row, col]:
        raise ValueError("No legal flip")
    choices = torch.where(valid[row] & (delta[row] == delta[row, col]))[0]
    others = choices[choices != col]
    if not len(others):
        raise ValueError("No matched random flip")
    random = int(others[torch.randint(len(others), (1,), generator=rng)])
    low = int(others[effect[row, others].abs().argmin()])
    return [
        (method, row, j, float(effect[row, j]), len(others))
        for method, j in (("gradient", col), ("random", random), ("low", low))
    ]


def bank_pairs(root):
    if file_sha256(root / "manifest.json") != BANK:
        raise ValueError("Unexpected panel")
    school = School(root, digest(["single-bit", 1]))
    groups = []
    for name in ("equal", "count"):
        practice = [
            (k, verify(s["row"]))
            for k, s in school.lessons.items()
            if s["skill_id"] == "ascii." + name
        ][:4]
        check = [
            (k, x)
            for k, x in school.cases("validation")
            if school.tree.case_skill[k] == "ascii." + name
        ][:4]
        groups.append((practice, check))
    return groups


def run(parent, groups, record):
    seed = record["seed"]
    net = new_model(seed)
    with tempfile.TemporaryDirectory() as tmp:
        packet = immutable_copy(parent, Path(tmp) / "verified.pt", record["checkpoint"])
        meta = packet["meta"]
        if meta["round"] != 3 or meta["depth_screen"] != record["depth"]:
            raise ValueError("Unexpected training treatment")
        net.load_state_dict(packet["weights"])
        del packet
    if identity(net) != record["rounds"][-1]["candidate"]:
        raise ValueError("Weights differ")
    net.eval()
    net.eval_dtype = torch.float32
    net.requires_grad_(False)
    pairs = [s for split in (0, 1) for g in groups for _, s in g[split]]
    if len(pairs) != 16:
        raise ValueError("Incomplete panels")
    x, y = materialize(pairs, "cpu")

    def score():
        logits = repeated(net, x, 1, 1)
        if not torch.isfinite(logits).all():
            raise ValueError("Nonfinite output")
        pred = logits.argmax(-1)
        loss = F.cross_entropy(logits.double().transpose(1, 2), y, reduction="none")
        return loss.sum(1) / (y != -100).sum(1), pred

    before, _ = score()
    proj = Projection(net, "prefix")
    base = proj.packet["data"].clone()
    u = codes(base)
    proj.p.requires_grad_(True)
    # Only practice inputs enter the gradient calculation.
    xp, yp = materialize(pairs[:8], "cpu")
    z = repeated(net, xp, 1, 1)
    loss = F.cross_entropy(z.double().transpose(1, 2), yp, reduction="none")
    (loss.sum(1) / (yp != -100).sum(1)).mean().backward()
    rng = torch.Generator().manual_seed(seed + 7)
    choices = [
        (bit, select(u, proj.mask, proj.scale, proj.p.grad, bit, rng))
        for bit in range(4)
    ]
    labels = [
        "practice_equal",
        "practice_count",
        "validation_equal",
        "validation_count",
    ]

    def chunks(v):
        return dict(zip(labels, v.reshape(4, 4).mean(1).tolist(), strict=True))

    rows = []
    with torch.no_grad():
        original = identity(net)
        baseline, pred = score()
        for bit, decisions in choices:
            for method, row, col, predicted, count in decisions:
                byte = col // 2
                shift = bit + 4 * (col % 2)
                proj.packet["data"][row, byte] ^= 1 << shift
                proj.expand()
                actual, new = score()
                delta = actual - baseline
                changed = (new != pred) & (y != -100)

                def hits(p):
                    return ((p == y) | (y == -100)).all(1)[8:]

                rows.append(
                    {
                        "bit": bit,
                        "method": method,
                        "group": row,
                        "slot": col,
                        "predicted": predicted,
                        "measured": float(delta[:8].mean()),
                        "validation": float(delta[8:].mean()),
                        "by_panel": chunks(delta),
                        "alternatives": count,
                        "gained": int((hits(new) & ~hits(pred)).sum()),
                        "lost": int((hits(pred) & ~hits(new)).sum()),
                        "changed": int(changed[8:].sum()),
                    }
                )
                proj.packet["data"].copy_(base)
                proj.expand()
                restored, again = score()
                if (
                    not torch.equal(restored, baseline)
                    or not torch.equal(again, pred)
                    or identity(net) != original
                ):
                    raise ValueError("Reversion failed")
    return {
        "seed": seed,
        "source": record["checkpoint"],
        "converted": original,
        "matrix": KEY,
        "conversion_delta": chunks(baseline - before),
        "rows": rows,
    }


def main():
    p = argparse.ArgumentParser()
    for name in ["bank", "parents", "output"]:
        p.add_argument(name, type=Path)
    args = p.parse_args()
    budget()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    records = validate(
        json.loads(
            (
                Path(__file__).parents[1] / "docs/residual/fixture-v1/p4.json"
            ).read_bytes()
        )
    )
    groups = bank_pairs(args.bank)
    results = []
    for r in records[::3]:
        seed = r["seed"]
        src = args.parents / f"p4-{seed}" / f"p4-{seed}-1-1" / "parent.pt"
        results.append(run(src, groups, r))
        print(seed, digest(results[-1]), flush=True)
    with args.output.open("x") as f:
        f.write(json.dumps(results, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
