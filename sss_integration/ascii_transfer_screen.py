"""CPU diagnostics on verified copies. No optimization, blind bank or grants."""

import argparse
import itertools
import json
import os
import tempfile
import time
from collections import Counter
from pathlib import Path

import torch
from sss.records import digest, file_sha256
from sss.suites.ascii_school.exercises import labels, one, rand, word
from sss.suites.ascii_school.retrieval import key_swaps
from sss.suites.ascii_school.school import verify

from .ascii_recurrent import new_model, repeated
from .ascii_school_cuda import identity, load_checkpoint, materialize


def chains(n):
    """Two equally long disjoint chains, 258 labels at 128 hops, shuffled jointly."""
    if type(n) is not int or n < 1 or n > 128:
        raise ValueError("Expected 1–128 hops")
    r = rand(f"sss-transfer-pair-v1/{n}")
    names = labels(r, 2 * (n + 1))
    a, b = names[: n + 1], names[n + 1 :]
    values = [c + word(r, 4) for c in r.sample("ABCDEFGH", 2)]
    lines = []
    for chain, value in zip([a, b], values, strict=True):
        lines.extend(f"{i}->{j}" for i, j in itertools.pairwise(chain))
        lines.append(f"{chain[-1]}={value}")
    r.shuffle(lines)
    return [
        verify(
            one(
                "path_check",
                f"Start at {chain[0]}. Follow the arrows. Give the value. Say LOOP for a circle or MISSING for a lost link.\n"
                + " ".join(lines),
                answer,
            )
        )
        for chain, answer in zip([a, b], values, strict=True)
    ]


@torch.no_grad()
def check(model, depth, pairs):
    x, y = materialize(pairs, "cpu")
    z = repeated(model, x, depth, 1)
    if not torch.isfinite(z).all():
        raise ValueError("Nonfinite logits")
    ok = ((z.argmax(-1) == y) | (y == -100)).all(1)
    # materialize shifts targets one place left. The role tag is unsupervised.
    pos = torch.tensor([mask.index(1) - 1 for _, mask in pairs])
    i = torch.arange(len(pairs))
    truth = y[i, pos]
    if len(set(truth.tolist())) != len(pairs) or truth.min() < 32:
        raise ValueError("Expected distinct visible target initials")
    probs = z[i, pos].softmax(-1)
    pred = probs.argmax(1)
    return {
        "total": len(pairs),
        "exact": int(ok.sum()),
        "first": int((pred == truth).sum()),
        "distinct": len(set(pred.tolist())),
        "changed": sum(int(a != b) for a, b in itertools.pairwise(pred)),
        "comparisons": len(pred) - 1,
        "all_correct": int(ok.all()),
        "p_sum": float(probs[i, truth].sum()),
        "own_minus_other": float((probs[i, truth] - probs[i, truth.roll(1)]).sum()),
    }


def probe(net, depth):
    key = Counter()
    groups = []
    for (index, tool, pos), case in key_swaps(6):
        if not tool:
            if pos == 0:
                groups = []
            groups.append(case)
            if pos == 5:
                rec = check(net, depth, groups)
                key.update(rec)
                key["constant_tables"] += int(rec["distinct"] == 1)
    return {
        "loops": depth,
        "keys": dict(key),
        "chains": {
            str(n): check(net, depth, chains(n))
            for n in (1, 2, 4, 5, 8, 16, 32, 64, 128)
        },
    }


def main():
    import shutil

    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("receipt", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--index", type=int, required=True, choices=range(3))
    args = p.parse_args()
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "" or args.output.exists():
        raise ValueError("Expected an isolated CPU and a new output")
    torch.set_num_threads(min(len(os.sched_getaffinity(0)), 4))
    start = time.monotonic()
    record = json.loads(args.receipt.read_bytes())[args.index]
    seed = record["seed"]
    spec = record["depth"]
    t, k = spec["forward"], spec["backward"]
    source = args.root / f"p4-{seed}-{t}-{k}" / "slot1.pt"
    sig = source.with_suffix(".sha256")
    expect = record["checkpoint"]

    def sealed():
        if any(
            f.resolve() != f.absolute()
            or f.stat().st_nlink != 1
            or f.stat().st_mode & 0o222
            for f in (source, sig)
        ):
            raise ValueError("Only sealed copies")
        if (
            sig.read_text().split() != [expect, source.name]
            or file_sha256(source) != expect
        ):
            raise ValueError("Invalid checkpoint")
        return [(f.stat().st_ino, f.stat().st_ctime_ns) for f in (source, sig)]

    with tempfile.TemporaryDirectory() as tmp:
        before = sealed()
        local = Path(tmp) / "parent.pt"
        shutil.copyfile(source, local)
        if file_sha256(local) != expect or sealed() != before or source.samefile(local):
            raise ValueError("Source changed")
        local.with_suffix(".sha256").write_text(f"{expect}  parent.pt\n")
        s = load_checkpoint(local)
        if s["meta"]["round"] != 3 or s["meta"]["depth_screen"] != spec:
            raise ValueError("Wrong model")
        net = new_model(seed)
        net.load_state_dict(s["weights"])
        net.eval()
        net.eval_dtype = torch.float32
        if identity(net) != record["rounds"][-1]["candidate"]:
            raise ValueError("Checkpoint identity mismatch")
        del s
    out = {
        "seed": seed,
        "spec": spec,
        "parent": expect,
        "probes": [probe(net, d) for d in (1, 2, 4)],
        "seconds": time.monotonic() - start,
    }
    with args.output.open("x") as f:
        f.write(json.dumps(out, indent=2, allow_nan=False) + "\n")
    print(seed, t, k, digest(out), out["seconds"])


if __name__ == "__main__":
    main()
