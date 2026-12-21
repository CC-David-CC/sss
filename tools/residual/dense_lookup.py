"""Evaluate the existing same-table development panel on verified dense archives."""

import json
import sys
from pathlib import Path
from statistics import mean

import torch

from sss.suites.ascii_school.lookup_replay import verify_measurement
from sss_integration.ascii_same_table import screen

from .needle_move import file_sha256, identity, load_checkpoint, new_model, require
from .stage_pairs import SEEDS


def summary(rows):
    require(len(rows) == 96, "Unexpected panel length")
    for row in rows:
        verify_measurement(row)
    for tool in (False, True):
        group = [r for r in rows if r["tool"] is tool]
        require(sorted(r["index"] for r in group) == list(range(48)), "Unmatched panel")
        yield dict(
            tool=tool,
            tables=len(group),
            constant=sum(r["distinct"] == 1 for r in group),
            all_initials=sum(r["first"] == 6 for r in group),
            all_exact=sum(r["exact"] == 6 for r in group),
            **{k: sum(r[k] for r in group) for k in ("first", "exact", "changed")},
            **{
                k: mean(r[k] for r in group) for k in ("correct_p", "shift", "distinct")
            },
        )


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
        for row in summary(screen(net)):
            print(json.dumps(dict(seed=seed, end=end, **row)), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    replay(Path(sys.argv[1]), int(sys.argv[2]))
