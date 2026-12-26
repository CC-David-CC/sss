"""SSS TextModel adapter for the read-only memory curriculum."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch.nn import functional as F

from sss.records import digest, file_sha256
from sss.suites.episodic_memory.algebra import MODES
from sss.suites.episodic_memory.lexicon import ENDS, LABEL, LEX, PAD, WIDTH
from sss.suites.episodic_memory.worlds import VERSION
from tools.residual.prepare_memory import SCALES
from .dnpa_probe import identity
from .episodic_probe import PANELS, compiled, fingerprint, live, panels, readings, targets
from .story_dialogue import N, TextModel, adam, amp, update
from .structured_horizon import restore, snapshot, store

BATCH = 8
THROUGH = (1250, 12500, 125000)
POINTS = (0, 32, 96, 192, 384, 768, 1024, 1250, 1536, 2048, 3072, 4096, 6144, 8192, 9216,
          12288, 12500, 16384, 24576, 32768, 49152, 65536, 81920, 98304, 114688, 125000)


class Stream:
    """Each curriculum uses absolute cursors and the same aligned practice worlds."""

    def __init__(self, folder, mode):
        self.parts = []
        self.receipts = []
        for lo, hi in zip((0, *SCALES), SCALES):
            part = folder/str(hi)
            path = part/mode
            r = json.loads((part/"receipt.json").read_bytes())
            if ((r["version"], r["start"], r["stop"], r["lex"], r["width"], r["seed"]) !=
                    (VERSION, lo, hi, digest(LEX), WIDTH, 1701) or path.stat().st_size != 2*WIDTH*(hi-lo)
                    or file_sha256(path) != r["modes"][mode]["sha256"]):
                raise ValueError("Practice identity mismatch")
            self.receipts.append((r["worlds"], r["modes"][mode]["sha256"]))
            self.parts.append(np.memmap(path, dtype="<u2", mode="r").reshape(-1, WIDTH))

    def batch(self, i, repeat):
        cursor = (i % THROUGH[0] if repeat else i)*BATCH
        for a in self.parts:
            if cursor < len(a):
                data = a[cursor:cursor+BATCH]
                if len(data) != BATCH:
                    raise ValueError("Incomplete batch")
                return data
            cursor -= len(a)
        raise ValueError("Practice exhausted")


def learn(net, opt, data, device):
    # Release the previous batch before constructing the next forward graph.
    # Each step already clears gradients before backward and never accumulates.
    opt.zero_grad(set_to_none=True)
    sizes = (data != PAD).sum(1)
    length = int(sizes.max())
    z = torch.from_numpy(data[:, :length].astype(np.int64)).to(device)
    x, y = targets(z)
    y = y.masked_fill(y < 0, -100)
    with amp(device):
        loss = F.cross_entropy(net(x).flatten(0, 1), y.flatten())
    update(net, opt, loss)
    return loss.detach(), int(sizes.sum()), int((data >= LABEL).sum()), x.numel()


def setup(arch, seed, device, mini=False):
    torch.manual_seed(seed)
    net = TextModel(arch == "packet", ENDS, *((32, 64, 4, 2) if mini else ())).to(device)
    if not mini and sum(v.numel() for v in net.parameters()) != N:
        raise ValueError("Backbone size changed")
    return net, adam(net)


def sync(device):
    if device == "cuda":
        torch.cuda.synchronize()
    return perf_counter()


def run(data, dest, arch, mode, seed, device, stop, *, parent=None, checksum=None,
        repeat=False, mini=False, memory_fraction=None):
    if (arch not in ("packet", "sequence") or mode not in MODES or stop not in (*POINTS[1:], 2, 4)
            or bool(parent) != bool(checksum)):
        raise ValueError("Invalid schedule")
    dest.mkdir(mode=0o700)
    start = perf_counter()
    torch.use_deterministic_algorithms(True)
    if device == "cuda":
        if torch.cuda.device_count() != 1 or not torch.cuda.is_bf16_supported():
            raise ValueError("One BF16 GPU required")
        if memory_fraction is not None:
            torch.cuda.set_per_process_memory_fraction(memory_fraction)
    bank = Stream(data, mode)
    groups = panels(1 if mini else 8)
    probes = compiled(groups, mode)
    net, opt = setup(arch, seed, device, mini)
    design = dict(version=VERSION, arch=arch, mode=mode, seed=seed, batch=BATCH, repeat=repeat,
                  initial=identity(net), parameters=sum(p.numel() for p in net.parameters()),
                  device=device, torch=str(torch.__version__), inputs=bank.receipts, panels=fingerprint(groups),
                  lex=digest(LEX), grid=list(POINTS), optimizer="story_dialogue.adam", warmup=128)
    if parent:
        # A repeated-practice control forks once from exactly the same 10k checkpoint.
        if file_sha256(parent) != checksum:
            raise ValueError("Wrong restart identity")
        source = torch.load(parent, map_location="cpu", weights_only=True)
        fork = repeat and not source["design"]["repeat"]
        if fork and source["cursor"] != THROUGH[0]:
            raise ValueError("Replay must fork at 10k")
        del source
        prior = dict(design, repeat=False) if fork else design
        record = restore(parent, checksum, net, opt, prior, False, device)
        record.update(design=design, parent=checksum)
        last = record["rows"][-1]
        cursor, elapsed = last["step"], last["train_s"]
        tokens, labels, work = last["tokens"], last["labels"], last["positions"]
        if cursor >= stop:
            raise ValueError("Non-increasing continuation")
    else:
        if repeat:
            raise ValueError("Use the matched checkpoint for replay")
        record = dict(design=design, rows=[])
        cursor, elapsed, tokens, labels, work = 0, 0., 0, 0, 0
    print("begin", arch, mode, cursor, stop, design["initial"][:12], flush=True)
    for step in sorted(set(POINTS) | {stop}):
        if step > stop or step < cursor or step == cursor and record["rows"]:
            continue
        tick = sync(device)
        net.train()
        accumulated = torch.zeros((), device=device)
        for i in range(cursor, step):
            if i < 128:
                for group in opt.param_groups:
                    group["lr"] = .0003*(i+1)/128
            loss, used, targets_n, positions = learn(net, opt, bank.batch(i, repeat), device)
            accumulated.add_(loss)
            tokens += used
            labels += targets_n
            work += positions
        elapsed += sync(device)-tick
        opt.zero_grad(set_to_none=True)
        probed = perf_counter()
        scores = readings(net, groups, probes, device)
        row = dict(step=step, examples=step*BATCH, unique=min(step, THROUGH[0])*BATCH if repeat else step*BATCH,
                   tokens=tokens, labels=labels, positions=work, train_s=elapsed, scores=scores, model=identity(net),
                   loss=accumulated.item()/(step-cursor) if step > cursor else None)
        if step in THROUGH:
            row["live"] = {p: live(net, groups[p], mode, device) for p in PANELS}
        row["probe_s"] = sync(device)-probed
        record["rows"].append(row)
        with (dest/f"step-{step}.json").open("x") as f:
            print(json.dumps(row, allow_nan=False), file=f)
        cursor = step
        print("step", step, "seconds", round(elapsed, 3), "exact",
              [scores[p]["exact"] for p in (*PANELS, "practice", "blind")],
              "peak", torch.cuda.max_memory_allocated() if device == "cuda" else 0, flush=True)
    if cursor != stop:
        raise ValueError("Incomplete run")
    pin = store(dest/"endpoint.pt", snapshot(net, opt, design, record, device))
    record.update(checkpoint=pin, elapsed=perf_counter()-start,
                  peak=torch.cuda.max_memory_allocated() if device == "cuda" else 0)
    with (dest/"run.json").open("x") as f:
        print(json.dumps(record, allow_nan=False), file=f)
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("arch", choices=("packet", "sequence"))
    p.add_argument("mode", choices=MODES)
    p.add_argument("--seed", type=int, default=7701)
    p.add_argument("--device", choices=("cpu", "cuda"), required=True)
    p.add_argument("--stop", type=int, required=True)
    p.add_argument("--parent", type=Path)
    p.add_argument("--checksum")
    p.add_argument("--repeat", action="store_true")
    p.add_argument("--memory-fraction", type=float)
    args = p.parse_args()
    run(**vars(args))


if __name__ == "__main__":
    main()
