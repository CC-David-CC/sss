"""Isolated conversion rehearsal. No gradients, optimizer step, checkpoint write or promotion."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_packed import (
    expand_binary,
    expand_ternary,
    expand_three_bit,
    ternary,
    three_bit,
)
from sss_integration.ascii_q4 import pack, unpack
from sss_integration.ascii_school_cuda import load_checkpoint

from .scratch_receipt import SEEDS, pinned, verify_state


def convert(x, bits):
    """Use the actual group size, deterministic initialization rounding and scale rule."""
    require(torch.isfinite(x).all().item(), "Nonfinite parent weight")
    encoder, decoder = {
        2: (ternary, expand_ternary),
        3: (three_bit, expand_three_bit),
        4: (pack, unpack),
    }[bits]
    p = encoder(x)
    y = decoder(p)
    require(torch.isfinite(y).all().item() and y.shape == x.shape, "Invalid conversion")
    return y, {
        "changed": int((x != y).sum()),
        "zeros": int((y == 0).sum()),
        "max_absolute_error": float((x - y).abs().max()),
        "code_bytes": p["data"].nbytes,
        "scale_bytes": p["scale"].nbytes,
    }


@torch.no_grad()
def inspect(root, seed):
    mode = "q1-sum4"
    d = root / mode / str(seed)
    public = Path(__file__).resolve().parents[2] / "docs/residual/long-inputs"
    proof = read(public / f"{mode}-{seed}-256.json")["proof"]
    paths = [d / name for name in ("slot0.pt", "slot0.sha256", "head.json")]
    hashes = [pinned(p) for p in paths]
    require(
        hashes[0] == proof["checkpoint"]
        and paths[1].read_text().split() == [hashes[0], "slot0.pt"],
        "Unexpected sealed parent",
    )
    state = load_checkpoint(paths[0])
    meta = state["meta"]
    require(
        read(paths[2]) == {"slot": "slot0", "digest": digest(meta)}
        and meta["round"] == 256
        and meta["step"] == 16384
        and meta["candidate"]["candidate_sha256"] == proof["endpoint"],
        "Wrong identity",
    )
    verify_state(state, mode, seed, meta)
    stats = {}
    elements = 0
    for packet in state["q4"]["codes"].values():
        x = expand_binary(packet)
        elements += x.numel()
        for bits in (2, 3, 4):
            x, delta = convert(x, bits)
            totals = stats.setdefault(str(bits), {})
            for field, value in delta.items():
                prev = totals.get(field, 0)
                totals[field] = (
                    max(prev, value) if field == "max_absolute_error" else prev + value
                )
    require([pinned(p) for p in paths] == hashes, "Source changed")
    require(elements == 30474240, "Wrong matrix coverage")
    return {
        "seed": seed,
        "checkpoint": hashes[0],
        "matrix_weights": elements,
        "conversions": stats,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    torch.set_num_threads(1)
    results = [inspect(args.root, s) for s in SEEDS]
    with args.output.open("x") as f:
        json.dump(
            {
                "study": "q1-lift-v1",
                "training_steps": 0,
                "order": [1, 2, 3, 4],
                "runs": results,
            },
            f,
            indent=2,
        )
        f.write("\n")
