"""Recover private stopped-answer flags from the three archived order references."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_substeps_extension import PARENTS
from sss.suites.ascii_school.reader_substeps_order import ENDS, plan
from .dnpa_probe import identity
from .reader_ba_long import require, restore
from .reader_compose_eval import evaluate, infer, ordering, prepare, score
from .reader_substeps import PIN, initialized
from .reader_substeps_compare import read_report
from .reader_substeps_fields import read_frame
from .reader_substeps_keys import generate
from .reader_substeps_order import rng_pins
from .structured_smoke import clock


@torch.inference_mode()
def originals(net, prepared, device, expected):
    """Use the unmodified native scorer, then independently reproduce its final predictions."""
    require(evaluate(net, prepared, device, trace_dependency=True) == expected, "Native replay drift")
    out = {}
    for panel, (bank, strata, forward, _, _) in prepared.items():
        x, op, y, *_ = bank
        predicted = []
        for left in range(0, len(y), 32):
            part = slice(left, left+32)
            args = net, x[part].to(device), op[part].to(device)
            answers, *_ = generate(*args, None)
            require(torch.equal(answers, infer(*args)["outputs"][:, -1]), "Free token drift")
            predicted.append(answers.cpu())
        responses = torch.cat(predicted)
        require(ordering(y[forward], responses[forward]) == expected[panel]["order"], "Order drift")
        out[panel] = {}
        for name, (names, ids) in strata.items():
            ref = expected[panel]["cells"][name]
            result, strict = score(y[ids], responses[ids], names)
            last = ref["stages"][-1]
            require(strict == ref["groups"] and all(result[k] == last[k] for k in
                    ("exact", "stop", "strict", "common")) and all(
                        all(v == last["edits"][edit][k] for k, v in values.items())
                        for edit, values in result["edits"].items()), "Different stopped responses")
            idx = ids[:, 0]
            hits = (responses[idx] == y[idx]).all(-1).int().tolist()
            require(sum(hits) == last["exact"] and all(a <= b for a, b in zip(strict, hits, strict=True)),
                    "Misaligned originals")
            out[panel][name] = hits
    return out


def check_reference(parent, seed, pin, device):
    cfg, row = parent["design"], parent["rows"][-1]
    require(seed in PARENTS and parent["sha256"] == pin == PARENTS[seed]
            and (cfg["arch"], cfg["schedule"], cfg["seed"], cfg["device"], cfg["torch"], cfg["mini"],
                 cfg["parameters"], cfg["panels"], row["step"]) ==
            ("packet", "staged", seed, device, str(torch.__version__), False, 30451712, PIN, ENDS[-1])
            and cfg["order"] == digest(plan(seed, seed, 0, ENDS[-1])), "Wrong order reference")


def replay(parent, pin, size, seed, source, device):
    start = clock(device)
    check_reference(parent, seed, pin, device)
    data = panels()
    require(digest(data) == PIN, "Changed panels")
    prepared = prepare(data, False)
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == parent["design"]["initial"], "Different initialization")
    state = read_frame(source, pin, size, parent, False)
    require(not source.read(1), "Extra checkpoint data")
    restore(net, opt, state, device)
    cpu, gpu = state["cpu"], state["gpu"]
    del state, opt
    row = parent["rows"][-1]
    expected = {name: panel["native"] for name, panel in row["scores"].items()}
    ready = clock(device)
    hits = originals(net, prepared, device, expected)
    require(identity(net) == row["model"] and all(p.grad is None for p in net.parameters())
            and torch.equal(torch.get_rng_state(), cpu)
            and (torch.equal(torch.cuda.get_rng_state(), gpu) if device == "cuda" else gpu is None),
            "Frozen checkpoint changed")
    return dict(seed=seed, stream=seed, phase=0, step=row["step"], model=row["model"], checkpoint=pin,
                panels=PIN, order=parent["design"]["order"], native=digest(expected), hits=hits,
                rng=rng_pins(device),
                setup_s=ready-start, replay_s=clock(device)-ready)


def private_write(path, result):
    raw = json.dumps(result, separators=(",", ":"), allow_nan=False).encode()
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    pin = sha256(raw).hexdigest()
    require(file_sha256(path) == pin, "Private replay readback failed")
    return pin


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("parent", type=Path)
    p.add_argument("receipt", type=Path)
    p.add_argument("seed", type=int, choices=tuple(PARENTS))
    p.add_argument("output", type=Path)
    p.add_argument("--source-fd", required=True, type=int)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    require(torch.cuda.device_count() == 1 and args.source_fd >= 3 and not args.output.exists(),
            "Need one device, a private stream and a new file")
    torch.cuda.set_per_process_memory_fraction(.0081)
    pin, length, _ = args.receipt.read_text().split()
    require(pin == PARENTS[args.seed] and 365000000 < int(length) < 400000000, "Different archive")
    with os.fdopen(args.source_fd, "rb") as source:
        result = replay(read_report(args.parent), pin, int(length), args.seed, source, "cuda")
    print("Verified", args.seed, pin, private_write(args.output, result))
