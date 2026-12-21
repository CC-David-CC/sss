"""Break down failures from a completed six-key CPU replay."""

import json
import sys
from collections import Counter
from pathlib import Path

import torch

from sss.suites.ascii_school.retrieval import key_swaps
from sss_integration.ascii_query_position import split_errors
from sss_integration.ascii_same_table import oracle

from .needle_move import (
    file_sha256,
    identity,
    load_checkpoint,
    materialize,
    new_model,
    require,
)


@torch.no_grad()
def classify(net, cases):
    oracle(cases)
    x, y = materialize(cases, "cpu")
    (j,) = {mask.index(1) - 1 for _, mask in cases}
    out = net(x)[:, j : j + 7]
    require(torch.isfinite(out).all(), "Bad logits")
    truth = y[:, j : j + 7]
    pred = out[:, 0].argmax(-1)
    c = Counter(split_errors(out, truth))
    c["first"] = int((pred == truth[:, 0]).sum())
    c["other_row"] = int(torch.isin(pred, truth[:, 0]).sum()) - c["first"]
    c["outside"] = 6 - c["first"] - c["other_row"]
    return c


def measure(net, seed, end, reference):
    counts = {False: Counter(), True: Counter()}
    cases = []
    for (_, tool, pos), pair in key_swaps():
        cases.append(pair)
        if pos == 5:
            counts[tool].update(classify(net, cases))
            cases = []
    for tool, c in counts.items():
        (r,) = [
            v
            for v in reference
            if (v["seed"], v["tool"], v["end"]) == (seed, tool, end)
        ]
        require(
            c["first"] == r["first"]
            and c["complete"] == r["exact"]
            and c["first"] + c["other_row"] + c["outside"] == 288,
            "Different replay",
        )
        yield dict(seed=seed, end=end, tool=tool, **c)


if __name__ == "__main__":
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    root = Path(sys.argv[1])
    end, seed = map(int, sys.argv[2:])
    d = Path(f"docs/residual/dense{end}")
    (r,) = [
        v for v in json.loads((d / "sources.json").read_bytes()) if v["seed"] == seed
    ]
    p = root / f"dense-{seed}-{end}-v1" / "slot0.pt"
    require(file_sha256(p) == r["checkpoint"], "Archive mismatch")
    net = new_model(seed).eval().requires_grad_(False)
    net.eval_dtype = torch.float32
    net.load_state_dict(load_checkpoint(p)["weights"])
    require(identity(net) == r["candidate"], "Candidate mismatch")
    ref = list(map(json.loads, (d / "lookup.jsonl").read_text().splitlines()))
    for row in measure(net, seed, end, ref):
        print(json.dumps(row))
