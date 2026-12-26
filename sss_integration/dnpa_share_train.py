"""Fit reader gates on practice only and score paired dependencies by replay."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school import dnpa_exposure, dnpa_quota, dnpa_share
from sss.suites.ascii_school.dnpa_share import SEEDS, STEPS, order as schedule
from .dnpa_share import ExposureRun, QuotaRun, Run, encode, evaluate, panel
from .dnpa_context import clock
from .dnpa_probe import identity
from .dnpa_readers import ROUTERS, frozen
from .dnpa_regularization import full_match, minibatch, read, save, write


def advance(run, order, practice, step):
    events = []
    while run.step < step:
        e = order[16*run.step:16*(run.step+1)]
        inputs = minibatch(practice, torch.tensor(e, device=run.device))
        events.append(run.update(inputs))
    return events


def trajectory(run, order, practice, valid, held=None):
    rows, events, probes = [], [], []
    for t in STEPS:
        events.extend(advance(run, order, practice, t))
        v = evaluate(run, valid)
        rows.append(dict(step=t, model=identity(run.policy), groups=v["groups"], both=v["both"], nll=v["nll"]))
        if held is not None:
            probes.append(evaluate(run, held))
    return rows, events, probes


def restart(args, net, order, practice, ids):
    arm = "early_reader" if args.quota else "open_reader" if args.exposure else "reader"
    spec = dict(arm=arm, seed=6199, panels=ids, order=digest(order), parent=ROUTERS[6201])
    def new():
        return args.runner(net, 6199, arm, args.device)
    direct = new()
    advance(direct, order, practice, 16)
    split = new()
    advance(split, order, practice, 8)
    path = args.root / "restart.pt"
    checksum = save(path, split.state(spec), args.reserve)
    del split
    resumed = new()
    resumed.restore(read(path, checksum), spec)
    advance(resumed, order, practice, 16)
    if not full_match(direct.state(spec), resumed.state(spec)):
        raise ValueError("Split restart differs")
    return dict(step=16, split=8, model=identity(resumed.policy))


def pilot(args, ids, practice, valid):
    args.root.mkdir()
    order = args.schedule(6199)
    net = frozen(args.v2, args.v3, 6201, args.device)
    split = restart(args, net, order, practice, ids)
    print("restart", split)
    curves = {}
    for arm in ("oracle", "never"):
        run = args.runner(net, 6199, arm, args.device)
        rows, _, _ = trajectory(run, order, practice, valid)
        curves[arm] = rows
        print(arm, [r["groups"] for r in rows])
    middle, passed = args.protocol.select(curves)
    write(args.root / "pilot.json", dict(panels=ids, restart=split, curves=curves, middle=middle,
                                        passed=passed, order=digest(order), parent=ROUTERS[6201]))
    print(middle, passed)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("pilot", "train", "probe"))
    for name in ("v2", "v3", "root"):
        p.add_argument(name, type=Path)
    p.add_argument("--seed", type=int, choices=SEEDS)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--reserve", type=int, required=True)
    version = p.add_mutually_exclusive_group()
    version.add_argument("--exposure", action="store_true", help="Use the v12 practice exposure study")
    version.add_argument("--quota", action="store_true", help="Use the v13 equal access study")
    args = p.parse_args()
    args.protocol, args.runner = (dnpa_exposure, ExposureRun) if args.exposure else (dnpa_share, Run)
    args.schedule = schedule
    if args.quota:
        args.protocol, args.runner, args.schedule = dnpa_quota, QuotaRun, dnpa_quota.order
    if args.reserve < 0 or (args.mode == "pilot" and args.seed is not None):
        p.error("Invalid pilot or reserve")
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Allocate exactly one GPU")
        torch.cuda.set_per_process_memory_fraction(.04)
    probe = args.mode == "probe"
    splits = ("practice", "validation") + (("heldout",) if probe else ())
    data, ids = args.protocol.generate(splits)
    print(ids)
    practice = encode(data["practice"], args.device, practice=True)["original"]
    valid = panel(data["validation"], args.device)
    if args.mode == "pilot":
        return pilot(args, ids, practice, valid)
    calibration = json.loads((args.root / "pilot.json").read_text())
    if probe:
        held_id = ids.pop("heldout")
    if (ids != calibration["panels"] or args.protocol.select(calibration["curves"]) !=
            (calibration["middle"], calibration["passed"])):
        raise ValueError("Invalid pilot")
    held = panel(data["heldout"], args.device) if probe else None
    for i, seed in enumerate(SEEDS):
        if args.seed is not None and seed != args.seed:
            continue
        net = frozen(args.v2, args.v3, seed, args.device)
        order = args.schedule(seed)
        arms = args.protocol.ARMS
        offset = len(arms)//3*i
        for arm in arms[offset:] + arms[:offset]:
            path = args.root / f"{seed}-{arm}"
            spec = dict(parent=ROUTERS[seed], seed=seed, arm=arm, order=digest(order),
                        panels=ids, pilot=digest(calibration), torch=str(torch.__version__))
            if not probe:
                path.mkdir()
                warm = args.runner(net, seed, arm, args.device)
                advance(warm, order, practice, 2)
                evaluate(warm, valid)
                del warm
            run = args.runner(net, seed, arm, args.device)
            if args.device == "cuda":
                torch.cuda.reset_peak_memory_stats()
            start = clock(args.device)
            rows, events, probes = trajectory(run, order, practice, valid, held)
            if probe:
                record = json.loads((path / "curve.json").read_text())
                if (record["spec"] != spec or record["rows"] != rows
                        or record["events"] != events
                        or not full_match(run.state(spec), read(path / "end.pt", record["checksum"]))):
                    raise ValueError("Practice replay mismatch")
                write(path / "replay.json", dict(heldout=held_id, probes=probes))
                print(path.name, [p["groups"] for p in probes])
            else:
                checksum = save(path / "end.pt", run.state(spec), args.reserve)
                seconds = clock(args.device)-start
                peak = torch.cuda.max_memory_allocated() if args.device == "cuda" else None
                if not full_match(run.state(spec), read(path / "end.pt", checksum)):
                    raise ValueError("Reload mismatch")
                write(path / "curve.json", dict(spec=spec, rows=rows, events=events,
                                                 checksum=checksum, peak=peak, seconds=seconds))
                print(path.name, [r["groups"] for r in rows], round(seconds, 3))


if __name__ == "__main__":
    main()
