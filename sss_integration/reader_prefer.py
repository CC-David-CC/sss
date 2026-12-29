"""Two aligned greedy decodes of a frozen reader. Keep logits on the host."""

import argparse
import gc
import json
from pathlib import Path

import torch

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import ASSISTED, SEEDS, SPLITS, assigned
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_switch_early import subset
from tools.residual.reader_prefer import costs, measure
from tools.residual.reader_prefer_verify import (
    STACK, check, pins, protocol, source as record_source,
)
from tools.residual.reader_rehearse import read_arm
from .dnpa_probe import identity
from .reader_ba_long import restore
from .reader_compose_eval import prepare
from .reader_keep import inputs_and_reference, state_from
from .reader_rehearse_probe import assistance, rewrite
from .reader_relabel import aligned as spellings
from .reader_substeps import initialized
from .reader_sustain_probe import aligned, combined
from .reader_switch_early import check_state
from .structured_smoke import clock


@torch.inference_mode()
def capture(net, x, op, device):
    """Preserve native_decode's two forwards, including a wrong first or second token."""
    require(not net.training and x.shape == (len(op), 99) and len(x) > 0 and len(x) % 32 == 0,
            "Changed reader mode or batch")
    chunks = []
    for tokens, instructions in zip(x.split(32), op.split(32), strict=True):
        tokens, instructions = tokens.to(device), instructions.to(device)
        layers = net(tokens, instructions)
        first = layers[-1][0][:, 0]
        symbol = first.argmax(-1)
        second = net(tokens, instructions, symbol)[-1][0][:, 1]
        routes = torch.stack([layers[i][2] for i in (1, 2)], 1)
        traces = torch.stack([layers[i][1][:, :, 2] for i in (1, 2)], 1)
        require(first.shape == second.shape == (32, 32)
                and all(v.dtype == torch.float32 and torch.isfinite(v).all()
                        for v in (first, second, routes, traces)), "Invalid native scores")
        chunks.append((torch.stack((symbol, second.argmax(-1)), 1).cpu(), routes.argmax(-1).cpu(),
                       traces.argmax(-1).cpu(), first.cpu(), second.cpu()))
    reply, route, trace, a, b = [torch.cat(c) for c in zip(*chunks, strict=True)]
    result = reply, route, trace
    return result, a, b


def match_assisted(bank, direct, renamed):
    """Reconstruct the earlier instruction-aware caller separately from confidence."""
    x, op, y, loc, groups = bank
    _, rewritten = rewrite(x, op)
    changed = (rewritten != op)[:, None]
    ids = groups["BA"]
    base = tuple(v[ids] for v in direct[:2])
    assisted = tuple(torch.where(changed, other, native)[ids]
                     for native, other in zip(direct[:2], renamed[:2], strict=True))
    return assistance(base, assisted, y[ids], loc[ids])


@torch.inference_mode()
def observe(net, pairs, device, row, split, flags, timing):
    start = clock(device)
    require(len(pairs) == 8, "Changed table census")
    bank = aligned(prepare({split: pairs}, False)[split])
    original, other = spellings(pairs, bank)
    ready = clock(device)
    direct, d_first, d_second = capture(net, *original, device)
    middle = clock(device)
    renamed, r_first, r_second = capture(net, *other, device)
    stop = clock(device)
    timing[split+"_setup"] = ready-start
    timing[split+"_direct"] = middle-ready
    timing[split+"_global"] = stop-middle
    d_costs = costs(direct[0].tolist(), d_first.tolist(), d_second.tolist())
    r_costs = costs(renamed[0].tolist(), r_first.tolist(), r_second.tolist())
    t = row["offset"]
    native, assisted = row["native"][split], row["assisted"][split]
    got, hits = combined(direct, *bank[2:])
    require(got == native and all(bytes(v.tolist()) == flags[t, split, m] for m, v in hits.items()),
            "Original direct response or membership diverged")
    require(match_assisted(bank, direct, renamed) == assisted, "Original instruction-aware result diverged")
    def lists(prediction):
        return tuple(x.tolist() for x in prediction)
    result = measure(pairs, lists(direct), lists(renamed), d_costs, r_costs, native, assisted)
    timing[split+"_score"] = clock(device)-stop
    return result


def run(root, seed, wave, offset, prior_file, fd, *, prior_root=None):
    device = "cuda"
    begin = clock(device)
    protocol(root)
    require(str(torch.__version__) == STACK["torch"] and torch.get_default_dtype() == torch.float32
            and torch.are_deterministic_algorithms_enabled() and torch.cuda.device_count() == 1
            and torch.cuda.get_device_name(0) == "Tesla P4", "Changed P4 stack")
    name = assigned(seed, wave)
    data = panels()
    lesson, prior, reference = inputs_and_reference(root, seed, data, prior_root)
    design, _, child = lesson[:3]
    del lesson
    attrs, row = record_source(reference, name, offset)
    owner, arm, flags = read_arm(prior_file, design, prior)
    require(name == owner and reference["arms"][name] == arm, "Mismatched private record")
    sample = subset(data)
    net, opt = initialized(seed, True, device, False)
    require(identity(net) == child["design"]["initial"] and sum(p.numel() for p in net.parameters())
            == 30451712, "Wrong architecture")
    gc.collect()
    ready = clock(device)
    state = state_from(fd, design, name, arm["snapshots"][ASSISTED.index(offset)], offset)
    restore(net, opt, state, device)
    net.eval()
    check_state(net, opt, device, state)
    restored = clock(device)
    timing = dict(setup=ready-begin, restore=restored-ready)
    scores = {}
    for split in SPLITS:
        scores[split] = observe(net, sample[split], device, row, split, flags, timing)
    mark = clock(device)
    check_state(net, opt, device, state)
    timing["integrity"] = clock(device)-mark
    record = dict(**attrs, timing=timing, scores=scores, elapsed=clock(device)-begin,
                  peak=torch.cuda.max_memory_allocated())
    check(record, reference, name, offset)
    record["elapsed"] = clock(device)-begin
    return dict(**pins(reference), record=record)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("wave", type=int, choices=range(3))
    cli.add_argument("offset", type=int, choices=ASSISTED)
    cli.add_argument("prior_file", type=Path)
    cli.add_argument("--prior-root", type=Path, help="Separate pinned REHEARSE input tree")
    cli.add_argument("--source-fd", type=int, required=True)
    args = cli.parse_args()
    require(args.source_fd >= 3, "Expected checkpoint descriptor")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    result = run(args.root, args.seed, args.wave, args.offset, args.prior_file, args.source_fd,
                 prior_root=args.prior_root)
    print(json.dumps(result, allow_nan=False, separators=(",", ":")))
