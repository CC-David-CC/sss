"""One paired first-character intervention per distractor component."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import torch
from sss.suites.ascii_school.key_parts import panel

from .needle_move import file_sha256, identity, load_checkpoint, new_model, require
from .stage_pairs import SEEDS


@torch.no_grad()
def measure(net):
    cells = defaultdict(Counter)
    rows = list(panel())
    for i in range(0, len(rows), 16):
        group = rows[i : i + 16]
        x = torch.tensor(
            [list(d[: m.index(1)]) for _, (d, m), _ in group], dtype=torch.long
        )
        logits = net(x)[:, -1]
        require(torch.isfinite(logits).all(), "Invalid logits")
        probs = logits.double().softmax(-1)
        pred = logits.argmax(-1).tolist()
        for j, ((_, a, b), _, (target, left, right)) in enumerate(group):
            k = pred[j]
            original = pred[j - j % 4]
            cells[a, b].update(
                tables=1,
                hit=int(k == target),
                letter_row=int(k == left),
                digit_row=int(k == right),
                changed=int(k != original),
                recovered=int(k == target != original),
                corrupted=int(k != target == original),
                target_p=float(probs[j, target]),
                letter_p=float(probs[j, left]),
                digit_p=float(probs[j, right]),
            )
    for (a, b), c in cells.items():
        require(
            c["tables"] == 48
            and c["hit"]
            == cells[False, False]["hit"] + c["recovered"] - c["corrupted"],
            "Transition mismatch",
        )
        for key in ("target_p", "letter_p", "digit_p"):
            c[key] /= c["tables"]
        yield dict(letter=a, digit=b, **c)


def replay(root, end):
    pins = json.loads(Path(f"docs/residual/dense{end}/sources.json").read_bytes())
    require(sorted(r["seed"] for r in pins) == sorted(SEEDS), "Incomplete pins")
    for r in pins:
        seed = r["seed"]
        p = root / f"dense-{seed}-{end}-v1" / "slot0.pt"
        require(file_sha256(p) == r["checkpoint"], "Archive mismatch")
        net = new_model(seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        net.load_state_dict(load_checkpoint(p)["weights"])
        require(identity(net) == r["candidate"], "Candidate mismatch")
        for row in measure(net):
            print(json.dumps(dict(seed=seed, end=end, **row)), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    replay(Path(sys.argv[1]), int(sys.argv[2]))
