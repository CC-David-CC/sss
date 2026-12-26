"""CPU-only verification of a BA continuation before archive acknowledgment."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_ba_long import ARMS, BLOCKS, REFERENCE, schedule
from tools.residual.reader_ba_long import audit_block, census, check, load, replay, summarize
from tools.residual.reader_ordered import audit
from .dnpa_probe import identity
from .reader_ba_long import require
from .reader_compose import Composer
from .structured_delayed import optimizer


def validate_checkpoint(data, record, *, mini=False):
    require(0 < len(data) <= 400000000 and sha256(data).hexdigest() == record["sha256"], "Bad digest")
    state = torch.load(BytesIO(data), weights_only=True, map_location="cpu")
    cfg = record["design"]
    row = record["rows"][-1]
    require(state["design"] == cfg and state["cursor"] == row["step"] and state["model"] == row["model"]
            and state["run"] == {k: v for k, v in record.items() if k not in ("sha256", "save_s", "elapsed")},
            "Reading drift")
    require((state["gpu"] is None if mini else state["gpu"].dtype == torch.uint8
             and state["gpu"].ndim == 1 and state["gpu"].numel() > 0), "Bad GPU RNG")
    rng = torch.Generator()
    rng.set_state(state["cpu"])
    require(torch.equal(rng.get_state(), state["cpu"]), "Bad CPU RNG")
    net = Composer(cfg["cell"].startswith("packet"), *((32, 64, 4, 8) if mini else ()))
    net.load_state_dict(state["net"], strict=True)
    require(identity(net) == row["model"] and sum(p.numel() for p in net.parameters()) == cfg["parameters"],
            "Weights disagree")
    opt = optimizer(net)
    require(opt.state_dict()["param_groups"] == state["opt"]["param_groups"], "Optimizer differs")
    opt.load_state_dict(state["opt"])
    require(set(opt.state) == set(net.parameters()), "Missing parameter")
    for param, values in opt.state.items():
        require(torch.isfinite(param).all() and set(values) == {"exp_avg", "exp_avg_sq", "step"}
                and values["step"].item() == row["step"], "Bad AdamW state")
        for key in ("exp_avg", "exp_avg_sq"):
            value = values[key]
            require(value.shape == param.shape and value.dtype == param.dtype and torch.isfinite(value).all()
                    and (key != "exp_avg_sq" or value.min() >= 0), "Bad moment")


def verify(folder, seed, cell, anchor, earlier, stream):
    require(file_sha256(anchor) == REFERENCE and len(earlier) < len(BLOCKS), "Unknown lineage")
    parents = load(anchor)
    audit(parents, "BA", 8)
    for start, path in zip(BLOCKS, earlier):
        rows = load(path)
        require(len(rows) == 24, "Incomplete previous block")
        audit_block(parents, rows, start)
        parents = rows
    start = list(BLOCKS)[len(earlier)]
    parent = parents[schedule().index((seed, cell))]
    d = folder/str(seed)/cell
    result = summarize(d.parent, cell)
    check(result, parent, start, replay(tables(), seed, start), census(tables(), "BA"))
    data = stream.read(400000001)
    require(365000000 < len(data) <= 400000000
            and (d/"ready").read_text().split() == [result["sha256"], str(len(data))], "Wrong receipt")
    validate_checkpoint(data, json.loads((d/"run.json").read_bytes()))
    del result["retention"]
    with (d/"aggregate.checked").open("x") as output:
        print(json.dumps(result, allow_nan=False, separators=(",", ":")), file=output)
    print("aggregate check", result["sha256"], file_sha256(d/"aggregate.checked"), result["elapsed"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("cell", choices=ARMS)
    p.add_argument("anchor", type=Path)
    p.add_argument("earlier", type=Path, nargs="*")
    a = p.parse_args()
    verify(a.folder, a.seed, a.cell, a.anchor, a.earlier, sys.stdin.buffer)


if __name__ == "__main__":
    main()
