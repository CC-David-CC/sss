"""Short CPU interventions on disposable clones of verified 30M readers."""

import argparse
from contextlib import contextmanager
from copy import deepcopy
import json
from pathlib import Path
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_recovery import ARMS, READERS, STEPS, fresh
from sss.suites.ascii_school.structured_teaching import MASK
from .reader_exchange import NAMES, batch, behavior, controls, fingerprint, hits, identity, run
from .structured_delayed import optimizer
from .structured_smoke import restart, train

PRACTICE = "178e75af83d567eeb2f63dd13890c795d8a5c985cfccd695388e3ee49b74e9cf"
PANEL = "50a4bad3b73b1cdece46eb404901132bc245f513e85f3dc0182e0ea8fd99105e"


@contextmanager
def wiring(net, arm):
    if arm not in ARMS or len(net.layers) != 8:
        raise ValueError("Unknown removal")
    handles, prior = [], []

    def intervene(block):
        def hook(_, args, output):
            if output.shape[1] not in (99, 100):
                raise ValueError("Unexpected prompt position")
            if block == 3:
                if prior:
                    raise ValueError("Unused substitution")
                prior.append(output[:, 98])
                return
            y = output.clone()
            if block == 4 and arm in ("substitute", "permuted"):
                other = prior.pop()
                y[:, 98] = other if arm == "substitute" else other.roll(other.shape[-1]//2, -1)
            elif arm == "both" or (block == 4 and arm == "four") or (block == 6 and arm == "six"):
                y[:, 98] = 0.
            return y
        return hook

    try:
        indices = (3, 4, 6) if arm in ("substitute", "permuted") else (4, 6)
        for block in indices:
            handles.append(net.layers[block-1].out.register_forward_hook(intervene(block)))
        yield
        if prior:
            raise ValueError("Missing fourth block")
    finally:
        for h in handles:
            h.remove()


def prepare(groups):
    return {k: batch([g[k] for g in groups], "cpu")[:3] for k in NAMES}


def generate(net, x):
    stages = net(x)
    raw = stages[-1][0][:, 0]
    first = raw.argmax(-1)
    stop = net(x, first)[-1][0][:, 1].argmax(-1)
    return torch.stack((first, stop), 1), raw, stages[1][2].argmax(-1)


@torch.inference_mode()
def assess(net, panel):
    pred, truth, flags, margins, tops = {}, {}, [], {}, {}
    for k, (x, y, support) in panel.items():
        parts = [generate(net, piece) for piece in x.split(8)]
        pred[k], raw, loc = [torch.cat(t) for t in zip(*parts, strict=True)]
        truth[k] = y
        flags.append(hits(pred[k], y))
        margin = raw.gather(1, y[:, :1])-raw.scatter(1, y[:, :1], -torch.inf).amax(1, keepdim=True)
        margins[k] = float(margin.double().mean())
        tops[k] = int((loc == support).sum())
    ok = torch.stack(flags).all(0)
    check = controls(truth)
    blind = generate(net, torch.full_like(panel["original"][0][:8], MASK))[0]
    check["blind"] = behavior({k: blind.repeat(len(ok)//8, 1) for k in NAMES}, truth)
    return dict(score=behavior(pred, truth), controls={k: v["groups"] for k, v in check.items()},
                margin=margins, top=tops, private=ok.int().tolist())


@torch.inference_mode()
def probe(net, bank, panels):
    start = perf_counter()
    net.eval()
    pin = identity(net)
    fit = sum(int(hits(generate(net, x)[0], y).sum()) for x, y, _, _ in bank[:6])
    rows = {k: assess(net, panel) for k, panel in panels.items()}
    if identity(net) != pin:
        raise ValueError("Probe changed model")
    return dict(model=pin, fit=fit, panels=rows, seconds=perf_counter()-start)


def adapt(reader, bank, panels, arm, steps=STEPS):
    start = perf_counter()
    torch.manual_seed(7661)
    net = deepcopy(reader)
    net.taught = False
    opt = optimizer(net)
    with wiring(net, arm):
        proof = restart(net, opt, bank[:2], "cpu")
        if identity(net) != identity(reader) or opt.state:
            raise ValueError("Failed restoration")
        ready = perf_counter()
        rows, cursor, elapsed = [], 0, 0.
        for step in steps:
            t = perf_counter()
            losses = [train(net, opt, bank[j]) for j in range(cursor, step)]
            opt.zero_grad(set_to_none=True)
            elapsed += perf_counter()-t
            if step and any(int(v["step"]) != step for v in opt.state.values()):
                raise ValueError("Changed optimizer cursor")
            row = probe(net, bank, panels)
            row.update(step=step, train_s=elapsed, elapsed=perf_counter()-start,
                       interval=torch.stack(losses).mean(0).tolist() if losses else None)
            rows.append(row)
            cursor = step
            print(arm, step, row["fit"], [v["score"]["groups"] for v in row["panels"].values()],
                  round(row["elapsed"], 2), flush=True)
    restored = probe(net, bank, panels)
    if restored["model"] != rows[-1]["model"]:
        raise ValueError("Changed weights while restoring wiring")
    return dict(arm=arm, setup_s=ready-start, rows=rows, restored=restored, split=proof)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("reader", choices=READERS)
    p.add_argument("arm", choices=ARMS)
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    seed, cell, mode = ((7311, "packet_on", "repeat") if a.reader == "repeat" else (7611, a.reader, "single"))

    def trial(net, old):
        start = perf_counter()
        practice, groups = fresh()
        if digest([x.tokens() for x in practice]) != PRACTICE or fingerprint(groups) != PANEL:
            raise ValueError("Wrong schedule")
        pool = [batch(practice[i:i+8], "cpu") for i in range(0, len(practice), 8)]
        panels = {"old": prepare(old), "fresh": prepare(groups)}
        prep = perf_counter()-start
        data = adapt(net, pool, panels, a.arm)
        return dict(reader=a.reader, practice=PRACTICE, fresh=PANEL, preparation_s=prep, **data)

    result = run(a.root, seed, cell, mode, a.expected, trial)
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000:
        raise ValueError("Oversize result")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.reader, a.arm, result["total_s"])


if __name__ == "__main__":
    main()
