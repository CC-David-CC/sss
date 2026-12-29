"""One immutable P4 reader, two aligned passes per development panel."""

import argparse
import json
import os
from pathlib import Path

import torch

from sss.suites.ascii_school.reader_key_rank import require
from tools.residual.reader_relabel import check_inputs, measure
from tools.residual.reader_relabel_verify import FORKS, SEEDS, SPLITS, STACK, check, metadata, reference
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_compose_eval import prepare
from .reader_key_replay import sealed
from .reader_signal_probe import native_decode
from .reader_substeps import initialized
from .reader_switch_early import check_state, read
from .structured_smoke import clock


def aligned(pairs, bank):
    x, op, y, loc = bank[:4]
    require(x.shape == (96*len(pairs), 99) and len(x) % STACK["batch"] == 0, "Incomplete table bank")
    other = x.clone()
    other[:, 1] ^= 1
    other[:, 3:98:4] ^= 1
    second = op ^ 1
    check_inputs(pairs, tuple(v.tolist() for v in (x, op, y, loc)), (other.tolist(), second.tolist()))
    return (x, op), (other, second)


@torch.inference_mode()
def observe(net, pairs, bank, device):
    require(not net.training, "Expected a frozen reader")
    direct, other = aligned(pairs, bank)

    def decode(inputs):
        reply, route, trace = native_decode(net, *inputs, device)
        return reply.tolist(), route.tolist(), trace.tolist()

    return measure(pairs, decode(direct), decode(other))


def run(folder, switch, seed, stream):
    device = "cuda"
    start = clock(device)
    original, data = reference(switch, seed)
    private, length = sealed(folder, original)
    require(str(torch.__version__) == STACK["torch"] and torch.get_default_dtype() == torch.float32
            and torch.are_deterministic_algorithms_enabled() and torch.cuda.device_count() == 1
            and torch.cuda.get_device_name(0) == "Tesla P4", "Different execution stack")
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == private["design"]["initial"] and sum(p.numel() for p in net.parameters()) == 30451712,
            "Unexpected initialization")
    inputs = prepare(data, False)
    ready = clock(device)
    state = read(stream, private, length)
    restore(net, opt, state, device)
    net.eval()
    check_state(net, opt, device, state)
    restored = clock(device)
    timing = dict(setup=ready-start, restore=restored-ready)
    scores = {}
    for split in SPLITS:
        begin = clock(device)
        scores[split] = observe(net, data[split], inputs[split][0], device)
        timing[split] = clock(device)-begin
    begin = clock(device)
    check_state(net, opt, device, state)
    timing["integrity"] = clock(device)-begin
    record = dict(**metadata(original), scores=scores, timing=timing, elapsed=clock(device)-start,
                  peak=torch.cuda.max_memory_allocated())
    check(record, original, data)
    record["elapsed"] = clock(device)-start
    return record


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("switch", type=int, choices=FORKS)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("--source-fd", type=int, required=True)
    args = cli.parse_args()
    require(args.source_fd >= 3, "Missing checkpoint descriptor")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    with os.fdopen(args.source_fd, "rb") as f:
        output = run(args.folder, args.switch, args.seed, f)
    print(json.dumps(output, separators=(",", ":"), allow_nan=False))
