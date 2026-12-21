"""Measure changes in call decisions on matched SSS prefixes, without executing tools."""

import csv
import json
import sys
from pathlib import Path
from statistics import mean

from .call_choice import CALL, END_TURN, EOM, USER, cases, prefix, require


def variants(original):
    prompt = original[
        original.index(USER) + 1 : original.index(EOM, original.index(USER))
    ].decode()
    a, b = prompt.split()[2], prompt.split()[4][:2]
    stem = prompt.split(".")[0] + "."
    rows = {
        "original": prompt,
        "plural": stem,
        "singular": stem.replace("boxes", "box"),
        "padded": stem.replace("boxes", "box  "),
        "singular_long": prompt.replace("boxes", "box"),
        "padded_long": prompt.replace("boxes", "box  "),
        "no_both": prompt.replace("both", "some"),
        "blank_suffix": stem.ljust(len(prompt)),
    }
    for noun in ("box", "boxes"):
        for link in ("and", "not"):
            rows[noun + "_" + link] = (
                f"Read {noun} {a} {link} {b}. Give the requested values."
            )
    return {k: prefix(original, v, a) for k, v in rows.items()}


def run(bank, root):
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
    require(file_sha256(bank / "manifest.json") == PIN, "Bad bank")
    batch = [variants(original) for original, *_ in cases(validation(bank))]
    require(len(batch) == 32, "Incomplete panel")
    pins = json.loads(
        (
            Path(__file__).resolve().parents[2] / "docs/residual/dense2112/sources.json"
        ).read_text()
    )
    require([p["seed"] for p in pins] == [4201, 4202, 4203], "Bad seeds")
    for p in pins:
        seed = p["seed"]
        path = root / f"dense-{seed}-2112-v1" / "slot0.pt"
        require(file_sha256(path) == p["checkpoint"], "Bad checkpoint")
        net = new_model(seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        net.load_state_dict(load_checkpoint(path)["weights"])
        require(identity(net) == p["candidate"], "Bad model")
        choices = {}
        for name in batch[0]:
            x = torch.tensor([list(r[name]) for r in batch])
            logits = torch.cat([net(chunk)[:, -1].clone() for chunk in x.split(4)])
            require(torch.isfinite(logits).all(), "Invalid logits")
            picks = logits.argmax(-1).tolist()
            choices[name] = picks
            paired = ""
            if name.endswith("_not"):
                paired = sum(
                    a == CALL and b == END_TURN
                    for a, b in zip(choices[name[:-3] + "and"], picks, strict=True)
                )
            yield [
                seed,
                name,
                x.shape[1],
                picks.count(CALL),
                picks.count(END_TURN),
                mean((logits[:, CALL] - logits[:, END_TURN]).tolist()),
                paired,
            ]


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "seed",
            "cue",
            "prefix_length",
            "continue",
            "stop",
            "mean_call_minus_stop_logit",
            "both_correct",
        ]
    )
    w.writerows(run(*map(Path, sys.argv[1:])))
