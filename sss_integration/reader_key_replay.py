"""Read one sealed packet snapshot. The membership output is private."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_key_rank import PLAN, readings, require, schedule
from sss.suites.ascii_school.reader_substeps import panels
from .dnpa_probe import identity
from .reader_key_panel import diagnose
from .reader_substeps import PIN, initialized
from .reader_substeps_eval import prepare_tests, probe
from .reader_substeps_fields import read_frame
from .structured_smoke import clock


def sealed(folder, expected):
    receipt = (folder/"archive.ok").read_bytes()
    archive = expected["archive"]
    require(receipt == (folder/"ready").read_bytes()
            and digest(json.loads((folder/"aggregate.checked").read_bytes())) == archive["aggregate"],
            "Missing original archive verification")
    pin, size = receipt.decode().split()
    raw = (folder/"run.json").read_bytes()
    private = json.loads(raw)
    require(pin == private["sha256"] == expected["sha256"] == archive["sha256"]
            and 365000000 < int(size) == archive["size"] < 400000000
            and ("run_sha256" not in archive or sha256(raw).hexdigest() == archive["run_sha256"])
            and private["design"] == expected["design"]
            and all(private["rows"][-1][k] == expected["rows"][-1][k] for k in ("step", "model")),
            "Snapshot does not match the registered reader")
    return private, int(size)


def replay(net, data, device, expected):
    """Check all native controls and memberships before any intervention."""
    start = clock(device)
    prepared = prepare_tests(data)
    require(probe(net, prepared, device, True) == expected, "Unmodified assessment changed")
    ready = clock(device)
    scores, masks, seconds = {}, {}, {}
    for split in ("validation", "fresh"):
        begin = clock(device)
        scores[split], masks[split] = diagnose(net, device, data[split], prepared[0][split],
                                              prepared[1][split], expected[split])
        seconds[split] = clock(device)-begin
    return dict(replay_s=ready-start, diagnostic_s=seconds, scores=scores), masks


def run(folder, root, job, stream):
    device = "cuda"
    begin = clock(device)
    private, length = sealed(folder, readings(root)[job])
    cfg = private["design"]
    row = private["rows"][-1]
    data = panels()
    require(cfg["panels"] == PIN == digest(data) and cfg["torch"] == str(torch.__version__)
            and cfg["device"] == device and torch.get_default_dtype() == torch.float32,
            "Wrong panel or execution stack")
    net, optimizer = initialized(job[1], True, device, False)
    del optimizer
    require(identity(net) == cfg["initial"], "Reader initialization changed")
    ready = clock(device)
    state = read_frame(stream, private["sha256"], length, private, False)
    require(stream.read(1) == b"", "Additional checkpoint bytes")
    net.load_state_dict(state["net"])
    del state
    net.eval()
    require(identity(net) == row["model"], "Reader restore failed")
    restored = clock(device)
    report, masks = replay(net, data, device, row["scores"])
    require(identity(net) == row["model"] and all(p.grad is None for p in net.parameters()),
            "Reader or gradients changed")
    report.update(plan=PLAN, step=job[0], seed=job[1], checkpoint=private["sha256"],
                  parent=cfg["parent"], model=row["model"], panels=PIN, torch=cfg["torch"],
                  parameters=cfg["parameters"], setup_s=ready-begin, restore_s=restored-ready,
                  peak_bytes=torch.cuda.max_memory_allocated(), elapsed=clock(device)-begin)
    return dict(report=report, private_masks=masks)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("root", type=Path, help="directory containing the two published source files")
    cli.add_argument("index", type=int, choices=range(len(schedule())))
    cli.add_argument("--source-fd", type=int, required=True)
    args = cli.parse_args()
    torch.use_deterministic_algorithms(True)
    require(torch.cuda.device_count() == 1 and args.source_fd >= 3, "Require one device and a stream")
    torch.cuda.set_per_process_memory_fraction(.12)
    with os.fdopen(args.source_fd, "rb") as stream:
        result = run(args.folder, args.root, schedule()[args.index], stream)
    print(json.dumps(result, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
