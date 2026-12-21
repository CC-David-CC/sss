"""Factorial assessment of signs, group magnitudes and norms after direct Q1 updates."""

import argparse
from itertools import product
from pathlib import Path
import torch
from sss.records import canonical
from .ascii_packed import binary, expand_binary
from .ascii_round_quant import fixtures
from .ascii_research import score
from .ascii_school_cuda import make_net, load_checkpoint, identity


@torch.no_grad()
def assess(bank, parent, trial):
    a, b = map(load_checkpoint, (parent, trial))
    meta = b["meta"]
    q = b["q4"]
    if (
        q["mode"] != "q1-direct"
        or q["master"]
        or meta["intervention"]["parent"] != a["meta"]["candidate"]["candidate_sha256"]
    ):
        raise ValueError("Expected matching direct binary branch")
    net = make_net("small")
    net.load_state_dict(a["weights"])
    if identity(net) != meta["intervention"]["parent"]:
        raise ValueError("Wrong parent")
    pairs, skills = fixtures(bank)
    initial = {k: binary(v) for k, v in a["weights"].items() if v.ndim >= 2}
    if set(initial) != set(q["codes"]) or set(initial) & set(b["weights"]):
        raise ValueError("Wrong set of matrices")
    signs = scales = norms = total = 0
    for k, v in initial.items():
        new = q["codes"][k]
        delta = v["data"] ^ new["data"]
        total += delta.numel() * 8
        signs += sum(int(((delta >> i) & 1).sum()) for i in range(8))
        scales += int((v["scale"] != new["scale"]).sum())
    for k, v in b["weights"].items():
        if k == "omega":
            if not torch.equal(v, a["weights"][k]):
                raise ValueError("Position buffer changed")
        elif v.ndim == 1:
            norms += int((v != a["weights"][k]).sum())
        else:
            raise ValueError("Unexpected nonmatrix tensor")
    scores = []
    for i, j, k in product((0, 1), repeat=3):
        state = {
            name: (v if k else a["weights"][name]) for name, v in b["weights"].items()
        }
        for name, old in initial.items():
            new = q["codes"][name]
            state[name] = expand_binary(
                dict(
                    shape=old["shape"],
                    data=(new if i else old)["data"],
                    scale=(new if j else old)["scale"],
                )
            )
        net.load_state_dict(state)
        hits, loss = score(net, pairs, 2048)
        if i * j * k and (
            identity(net) != meta["candidate"]["candidate_sha256"]
            or set(hits) != set(meta["passed"])
        ):
            raise ValueError("Final checkpoint mismatch")
        scores.append(
            dict(
                signs=i,
                scales=j,
                norms=k,
                exact=len(hits),
                loss=loss,
                skills={
                    skill: sum(skills[h] == skill for h in hits)
                    for skill in sorted(set(skills.values()))
                },
            )
        )
    return dict(
        round=meta["round"],
        candidate=meta["candidate"]["candidate_sha256"],
        mode=meta["intervention"]["mode"],
        signs_changed=signs,
        scales_changed=scales,
        norms_changed=norms,
        matrix_entries=total,
        scores=scores,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("bank", "parent", "trial"):
        p.add_argument(k, type=Path)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(2)
    torch.cuda.set_per_process_memory_fraction(0.06)
    print(canonical(assess(**vars(p.parse_args()))).decode())
