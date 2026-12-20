"""Replay fixed SSS checkpoints through one-bit signs and symmetric Q2 through Q8."""

import argparse
import json
from pathlib import Path
from collections import Counter
import numpy as np
import torch
from sss.records import canonical
from .ascii_school_cuda import identity, make_net, load_checkpoint
from .ascii_precision import codes
from .ascii_packed import binary, expand_binary
from .ascii_research import score
from .ascii_round_quant import fixtures


def convert(x, bits):
    if (
        x.dtype != torch.float32
        or x.device.type != "cpu"
        or x.shape[-1] % 32
        or type(bits) != int
        or not 1 <= bits <= 8
    ):
        raise ValueError("Expected CPU FP32 groups and 1 to 8 bits")
    if bits == 1:
        packet = binary(x)
        return expand_binary(packet), packet["data"].numel() + 4 * packet[
            "scale"
        ].numel()
    q, s = codes(x, bits)
    bias = 1 << (bits - 1)
    u = (q + bias).byte().numpy()
    packed = np.stack([np.packbits((u >> i) & 1, axis=1) for i in range(bits)])
    restored = np.zeros_like(u)
    for i, plane in enumerate(packed):
        restored |= np.unpackbits(plane, axis=1) << i
    if not np.array_equal(restored, u):
        raise ValueError("Bit-plane round trip failed")
    return ((torch.from_numpy(restored).float() - bias) * s).view_as(
        x
    ), packed.nbytes + 4 * s.numel()


@torch.no_grad()
def run(bank, checkpoint):
    packet = load_checkpoint(checkpoint)
    meta = packet["meta"]
    net = make_net("small")
    state = packet["weights"]
    net.load_state_dict(state)
    sha = identity(net)
    if sha != meta["candidate"]["candidate_sha256"]:
        raise ValueError("Frozen weights changed")
    pairs, skills = fixtures(bank)
    reference = set(meta["passed"])
    records = []
    for bits in (32, 1, 2, 3, 4, 5, 6, 7, 8):
        size = 0
        for k, w in net.named_parameters():
            x = state[k].cpu()
            if bits == 32 or x.ndim < 2:
                y, n = x, x.numel() * 4
            else:
                y, n = convert(x, bits)
            w.copy_(y)
            size += n
        hits, loss = score(net, pairs, 2048)
        passed = set(hits)
        if bits == 32 and passed != reference:
            raise ValueError("Original exact answers changed")

        def counts(ids):
            c = Counter(skills[i] for i in ids)
            return {k: c[k] for k in sorted(set(skills.values()))}

        records.append(
            dict(
                bits=bits,
                bytes=size,
                loss=loss,
                exact=len(hits),
                lost=len(reference - passed),
                gained=len(passed - reference),
                skills=counts(passed),
                lost_skills=counts(reference - passed),
                gained_skills=counts(passed - reference),
            )
        )
    return dict(candidate=sha, round=meta["round"], results=records)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("checkpoint", type=Path)
    args = p.parse_args()
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(0.06)
    print(canonical(run(**vars(args))).decode())
