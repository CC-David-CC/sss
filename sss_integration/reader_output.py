"""Cross two frozen outputs without ever replacing an input embedding."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_output import (
    ARMS, CELLS, PLAN, SEEDS, SPLITS, diagonal, references, require, same_rows,
)
from .dnpa_probe import identity
from .reader_key_replay import sealed
from .reader_substeps import PIN, initialized
from .reader_switch_early import read
from .reader_switch_probe import panel, prepare_sample
from .structured_smoke import clock


def readout_id(net):
    h = sha256()
    for name, tensor in sorted(net.state_dict().items()):
        if name == "token.weight" or name.startswith("norm."):
            h.update(name.encode())
            h.update(tensor.detach().contiguous().cpu().numpy().tobytes())
    return h.hexdigest()


def project(net, state):
    return F.linear(net.norm(state[:, 98:]), net.token.weight)


class Readout:
    """Only the final projection changes. The body embeds even the new answer."""

    def __init__(self, body, output):
        self.body, self.output = body, output
        self.first = sha256()
        self.calls = 0

    def __call__(self, tokens, previous=None):
        stages = self.body(tokens, previous=previous)
        logits, trace, route, state = stages[-1]
        require(torch.equal(project(self.body, state), logits), "Different native projection")
        if previous is None:
            for value in (state[:, 98:], stages[1][2].argmax(-1)):
                self.first.update(value.detach().contiguous().cpu().numpy().tobytes())
        chosen = project(self.output, state)
        require(torch.isfinite(chosen).all() and
                (self.body is not self.output or torch.equal(chosen, logits)), "Invalid output")
        self.calls += 1
        return [*stages[:-1], (chosen, trace, route, state)]


def check_memberships(actual, frozen):
    for split, programs in actual.items():
        for name, arms in programs.items():
            for mode in ARMS:
                for event in ("original", "strict"):
                    bits = arms[mode][event].int().tolist()
                    expected = frozen[split][name][mode][event]
                    require(all(type(b) is int and b in (0, 1) for b in expected)
                            and bits == expected, "Different diagonal membership")


@torch.inference_mode()
def measure(nets, sample, device, frozen, masks):
    cells = {}
    for name in CELLS:
        start = clock(device)
        body, output = name
        diagonal_cell = body == output
        net = Readout(nets[body], nets[output])
        scores, paths = {}, {}
        for split, inputs in sample.items():
            previous = None if diagonal_cell else baseline[split]
            scores[split], paths[split] = panel(net, inputs, device, previous)
        require(net.calls*32 == 5*sum(len(p[0]) for p in sample.values()), "Unexpected forward count")
        if diagonal_cell:
            diagonal(scores, frozen[body])
            check_memberships(paths, masks[body])
            baseline, signature = paths, net.first.digest()
        else:
            require(net.first.digest() == signature, "Changed first state or row")
            same_rows(scores, cells[body*2]["scores"])
        cells[name] = dict(body=identity(nets[body]), readout=readout_id(nets[output]),
                           scores=scores, seconds=clock(device)-start)
    return cells


def load_reader(stream, folder, expected, device):
    record, size = sealed(folder, expected)
    net, opt = initialized(record["design"]["seed"], True, device, False)
    del opt
    require(identity(net) == record["design"]["initial"] and
            sum(p.numel() for p in net.parameters()) == 30451712, "Wrong initialization")
    saved = read(stream, record, size)
    net.load_state_dict(saved["net"])
    del saved
    net.eval()
    net.requires_grad_(False)
    require(identity(net) == record["rows"][-1]["model"], "Wrong model")
    return net


def run(root, seed, folders, streams, replays):
    device = "cuda"
    begin = clock(device)
    sources, frozen = references(root, seed)
    data = panels()
    require(digest(data) == PIN and torch.get_default_dtype() == torch.float32
            and all(v["panels"] == PIN and v["torch"] == str(torch.__version__)
                    for v in frozen.values()), "Changed panels or execution")
    sample = prepare_sample({s: data[s] for s in SPLITS})
    masks = {}
    for label, path in zip("PC", replays, strict=True):
        raw = json.loads(path.read_bytes())
        require(raw["report"] == frozen[label], "Different frozen comparison")
        masks[label] = raw["private_masks"]
    ready = clock(device)
    nets, pins = {}, {}
    for label, folder, stream in zip("PC", folders, streams, strict=True):
        src = sources[label]
        model = load_reader(stream, folder, src, device)
        nets[label] = model
        pins[label] = dict(step=src["rows"][-1]["step"], checkpoint=src["sha256"],
                           model=identity(model), readout=readout_id(model))
    restored = clock(device)
    print("Verified both readers", seed, file=sys.stderr, flush=True)
    cells = measure(nets, sample, device, frozen, masks)
    scored = clock(device)
    for label, net in nets.items():
        require(identity(net) == pins[label]["model"] and readout_id(net) == pins[label]["readout"]
                and all(p.grad is None for p in net.parameters()), "Reader changed")
    return dict(plan=PLAN, seed=seed, panels=PIN, torch=str(torch.__version__), parameters=30451712,
                sources=pins, cells=cells, setup_s=ready-begin, restore_s=restored-ready,
                verify_s=clock(device)-scored, elapsed=clock(device)-begin, peak=torch.cuda.max_memory_allocated())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("seed", type=int, choices=SEEDS)
    cli.add_argument("--folders", required=True, nargs=2, type=Path)
    cli.add_argument("--key-replays", required=True, nargs=2, type=Path)
    cli.add_argument("--fds", required=True, nargs=2, type=int)
    args = cli.parse_args()
    require(min(args.fds) >= 3 and len(set(args.fds)) == 2 and torch.cuda.device_count() == 1,
            "Require two readers and one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    with os.fdopen(args.fds[0], "rb") as p, os.fdopen(args.fds[1], "rb") as c:
        result = run(args.root, args.seed, args.folders, (p, c), args.key_replays)
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))
