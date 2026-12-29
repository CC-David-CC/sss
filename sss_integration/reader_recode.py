"""Read a frozen state through an existing guarded descriptor and cross two field prompts."""

import argparse
import gc
import json
from pathlib import Path

import torch

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import ASSISTED, SEEDS, SPLITS, assigned, source
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_recode import measure
from tools.residual.reader_recode_checks import verify_panel
from tools.residual.reader_recode_verify import (
    STACK, checked, pins, protocol, read, source as prior_state,
)
from tools.residual.reader_rehearse import anchor, check, controls, read_arm
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_keep import state_from
from .reader_substeps import initialized
from .reader_switch_early import check_state
from .reader_switch_probe import decode, prepare_sample
from .structured_smoke import clock


@torch.inference_mode()
def observe(net, pairs, device, row, split, flags, timing):
    require(not net.training and split in SPLITS and len(pairs) == 8, "Changed reader or panel")
    begin = clock(device)
    sample = prepare_sample({split: pairs})[split]
    values, keys, gold, _, _, ids = sample[:6]
    require(values.shape == keys.shape == (384, 99) and len(ids) == 192, "Changed bank")
    ready = clock(device)
    value, key = decode(net, values, keys, device)
    finished = clock(device)
    panel, path = measure(pairs, key["full"].tolist(), value["full"].tolist())
    t = row["offset"]
    b = ids[keys[ids, 1] == 13]
    hit = (key["full"][b] == gold[b]).all(1)
    require(bytes(hit.tolist()) == flags[t, split, "b_returned"]
            and path == (flags[t, split, "path"], flags[t, split, "strict"]),
            "Different original path membership")
    verify_panel(panel, row["scores"][split])
    timing.update({split+"_setup": ready-begin, split+"_decode": finished-ready,
                   split+"_score": clock(device)-finished})
    return panel


def load_history(root, seed, data, *, prior_root=None):
    """Read older pinned inputs from an optional second tree. The joined report stays local."""
    here = root if prior_root is None else prior_root
    design, _, child = source(here, seed, data)[:3]
    prior = anchor(here, design)
    reference = check(read(root/f"rehearse-{seed}.json"), design, prior, controls(data))
    return design, child, prior, reference


def run(root, seed, wave, offset, prior_file, fd, *, prior_root=None):
    device = "cuda"
    begin = clock(device)
    protocol(root)
    require(str(torch.__version__) == STACK["torch"] and torch.get_default_dtype() == torch.float32
            and torch.are_deterministic_algorithms_enabled() and torch.cuda.device_count() == 1
            and torch.cuda.get_device_name(0) == "Tesla P4", "Changed deterministic stack")
    arm = assigned(seed, wave)
    data = panels()
    design, child, prior, reference = load_history(root, seed, data, prior_root=prior_root)
    attrs, row = prior_state(reference, arm, offset)
    owner, raw, flags = read_arm(prior_file, design, prior)
    require(owner == arm and raw == reference["arms"][arm], "Wrong private record")
    sample = subset(data)
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == child["design"]["initial"] and sum(p.numel() for p in net.parameters())
            == 30451712, "Wrong initial reader")
    gc.collect()
    start = clock(device)
    state = state_from(fd, design, arm, raw["snapshots"][ASSISTED.index(offset)], offset)
    restore(net, opt, state, device)
    net.eval()
    check_state(net, opt, device, state)
    timing = dict(setup=start-begin, restore=clock(device)-start)
    scores = {p: observe(net, sample[p], device, row, p, flags, timing) for p in SPLITS}
    before = clock(device)
    check_state(net, opt, device, state)
    timing["integrity"] = clock(device)-before
    record = dict(attrs, scores=scores, timing=timing, elapsed=clock(device)-begin,
                  peak=torch.cuda.max_memory_allocated())
    checked(record, reference, arm, offset)
    record["elapsed"] = clock(device)-begin
    return dict(**pins(reference), record=record)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("wave", type=int, choices=range(3))
    cli.add_argument("offset", type=int, choices=ASSISTED)
    cli.add_argument("prior_file", type=Path)
    cli.add_argument("--source-fd", type=int, required=True)
    cli.add_argument("--prior-root", type=Path,
                     help="Read older study inputs and anchors from this frozen results tree")
    args = cli.parse_args()
    require(args.source_fd >= 3, "Expected checkpoint descriptor")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    report = run(args.root, args.seed, args.wave, args.offset, args.prior_file, args.source_fd,
                 prior_root=args.prior_root)
    print(json.dumps(report, allow_nan=False, separators=(",", ":")))
