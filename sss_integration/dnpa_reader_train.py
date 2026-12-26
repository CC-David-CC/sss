"""Bounded partial-feedback runs. No held-out optimization or scoring."""

import argparse
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.dnpa_generalization import panel_ids
from sss.suites.ascii_school.dnpa_readers import reader_panels
from .dnpa_context import clock
from .dnpa_probe import identity
from .dnpa_readers import ARMS, ROUTERS, Experiment, frozen
from .dnpa_regularization import full_match, minibatch, read, save, write
from .dnpa_student import batch
from .dnpa_train import schedule, score

STEPS = (0, 24, 48, 96, 192)


def snapshot(run, spec):
    return dict(spec=spec, step=run.step, queue=run.queue,
                weights={k: p.detach() for k, p in run.net.named_parameters() if p.requires_grad},
                head=run.head.state_dict(), opt=run.opt.state_dict(), fit=run.fit.state_dict(),
                cpu=torch.get_rng_state(), cuda=torch.cuda.get_rng_state() if run.device == "cuda" else None)


def restore(run, state, spec, step):
    if (state["step"] != step or state["spec"] != spec or spec["arm"] != run.arm
            or spec["seed"] not in ROUTERS or run.name != f'{spec["seed"]}-{run.arm}'
            or set(state["weights"]) != set(snapshot(run, spec)["weights"])):
        raise ValueError("Changed experiment")
    run.net.load_state_dict({**run.net.state_dict(), **state["weights"]})
    run.head.load_state_dict(state["head"])
    run.opt.load_state_dict(state["opt"])
    run.fit.load_state_dict(state["fit"])
    run.step = step
    if (state["queue"] is not None) != (run.arm == "delayed" and step > 0):
        raise ValueError("Missing or unexpected delayed feedback")
    run.queue = tuple(t.to(run.device) for t in state["queue"]) if state["queue"] else None
    torch.set_rng_state(state["cpu"])
    if run.device == "cuda":
        torch.cuda.set_rng_state(state["cuda"])


def trajectory(run, inputs, indices):
    practice, validation = inputs
    for step in STEPS:
        traces = []
        while run.step < step:
            traces.append(run.update(minibatch(practice, indices[run.step])))
        yield dict(step=step, student=identity(run.net), predictor=identity(run.head),
                   fit=score(run.net, {k: v[:192] for k, v in practice.items()}, "ste")[0],
                   validation=score(run.net, validation, "ste")[0]), traces


def contract(seed, arm, ids, order, device):
    return dict(seed=seed, arm=arm, panels=ids, order=digest(order), parent=ROUTERS[seed],
                device=device, torch=str(torch.__version__))


def train(args, seed, anchor, inputs, ids):
    order = schedule(seed, 1536, 192)
    indices = torch.tensor(order, device=args.device)
    offset = 3 * (seed - 6201)
    for arm in args.arms or ARMS[offset:] + ARMS[:offset]:
        path = args.root / f"{seed}-{arm}"
        path.mkdir()
        spec = contract(seed, arm, ids, order, args.device)
        warm = Experiment(seed, arm, anchor, args.device)
        for idx in indices[:3]:
            warm.update(minibatch(inputs[0], idx))
        del warm
        if args.device == "cuda":
            torch.cuda.reset_peak_memory_stats()
        start = clock(args.device)
        run = Experiment(seed, arm, anchor, args.device)
        rows, events = [], []
        for row, traces in trajectory(run, inputs, indices):
            rows.append(row)
            events.extend(traces)
        checksum = save(path / "end.pt", snapshot(run, spec), args.reserve)
        # Ordered private records. Each row is one table packet within the execution batch.
        write(path / "events.json", dict(execution=run.name, packets=order, events=events))
        wall = clock(args.device) - start
        if not full_match(read(path / "end.pt", checksum), snapshot(run, spec)):
            raise ValueError("Restart state differs")
        write(path / "curve.json", dict(spec=spec, rows=rows, checksum=checksum, wall_s=wall,
                                        peak=torch.cuda.max_memory_allocated() if args.device == "cuda" else None))
        print(run.name, [r["validation"]["correct"] for r in rows], round(wall, 3), flush=True)


def main(probe=None):
    p = argparse.ArgumentParser()
    for path in ("v2", "v3", "root"):
        p.add_argument(path, type=Path)
    p.add_argument("--seed", nargs="+", type=int, choices=ROUTERS, required=True)
    p.add_argument("--arms", nargs="+", choices=ARMS)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    if probe is None:
        p.add_argument("--reserve", type=int, required=True)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    panels = reader_panels()
    ids = panel_ids(panels)
    print(ids, flush=True)
    inputs = tuple(batch(panels[k], args.device) for k in ("practice", "validation"))
    if probe is None:
        if args.reserve < 0:
            p.error("Invalid reserve")
        args.root.mkdir(exist_ok=True)
    for seed in args.seed:
        anchor = frozen(args.v2, args.v3, seed, args.device)
        if probe is None:
            train(args, seed, anchor, inputs, ids)
        else:
            probe(args, seed, anchor, inputs, ids, panels["heldout"])


if __name__ == "__main__":
    main()
