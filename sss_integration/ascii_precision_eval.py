"""Frozen score after simulated groupwise weight-only rounding."""

import argparse
from pathlib import Path
import json
import torch
from sss_integration.ascii_precision import codes
from sss_integration.ascii_research import score
from sss_integration.ascii_school_cuda import load_checkpoint, make_net, identity


@torch.no_grad()
def trial(net, pairs, path):
    packet = load_checkpoint(path)
    state = packet["weights"]
    net.load_state_dict(state)
    if identity(net) != packet["meta"]["candidate"]["candidate_sha256"]:
        raise ValueError("Changed weights")
    original = set(packet["meta"]["passed"])
    result = {}
    for bits in (32, 8, 4):
        if bits != 32:
            for k, w in net.named_parameters():
                if w.ndim >= 2:
                    q, s = codes(state[k].cuda(), bits)
                    w.copy_((q * s).view_as(w))
        hits, nll = score(net, pairs, 2048)
        if bits == 32 and original != set(hits):
            raise ValueError("Frozen decisions differ")
        result[bits] = dict(
            exact=len(hits),
            lost=len(original - set(hits)),
            gained=len(set(hits) - original),
            loss=nll,
        )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("root", type=Path)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(2)
    torch.cuda.set_per_process_memory_fraction(0.08)
    from sss.suites.ascii_school.stability import validation
    from sss.suites.ascii_school.school import verify
    import gzip

    validation(args.bank)
    with gzip.open(args.bank / "validation.jsonl.gz", "rb") as f:
        data = [json.loads(line) for line in f]
    pairs = [(row["id"], verify(row)) for row in data]
    net = make_net("small")
    print(
        json.dumps(
            {
                str(seed): {
                    mode: trial(net, pairs, args.root / mode / str(seed) / "slot0.pt")
                    for mode in ("constant", "quarter")
                }
                for seed in (4201, 4202)
            }
        )
    )
