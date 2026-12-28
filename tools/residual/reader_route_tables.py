"""Rebuild the frozen exchange tables with a single verification of the training histories."""

import argparse
import json
from pathlib import Path

from .reader_route_exchange import (
    CONDITIONS, CONTRASTS, EDITS, NAMES, PANELS, STEPS, blocks, csv_bytes, effects, require,
    schedule, verified,
)
from .reader_route_overlap import diagnosis


def program_rows(panel):
    for first, second in CONDITIONS:
        key = first+"_"+second
        for program in NAMES:
            r = panel["cells"][key][program]
            edits = {name+"_"+measure: r["edits"][name][measure]
                     for name in EDITS for measure in ("both", "flips")}
            yield dict(condition=key, program=program, n=panel["calls"]//8,
                       **{k: r[k] for k in ("first", "second", "joint", "exact_joint",
                                            "exact", "stop", "margin", "strict", "followed_swap")},
                       **edits)


def transitions(panel):
    for label, (source, target) in CONTRASTS.items():
        for program in NAMES:
            changes = panel["changes"][label][program]
            yield dict(source=source, target=target, program=program,
                       **{kind+"_"+event: changes[kind][event]
                          for kind in ("exact", "strict") for event in ("kept", "lost", "gained")})


def tables(folder, end):
    grid = blocks(end)
    rows = {k: [] for k in ("effects", "overlap", "programs", "transitions", "timing")}
    for job in schedule():
        step, seed, arm = job
        if step > end:
            continue
        item = json.loads((folder/f"routes-{seed}-{arm}-{step}.json").read_bytes())
        verified(item, job, grid[seed, arm, step])
        run = dict(step=step, seed=seed, arm=arm)
        timing = dict(**run, elapsed=item["elapsed"], restore_s=item["restore_s"])
        paired = [list(effects(item["scores"][p]["cells"])) for p in PANELS]
        for pair in zip(*paired, strict=True):
            require(len({e["target"] for e in pair}) == 1, "Unpaired interventions")
            for p, e in zip(PANELS, pair, strict=True):
                rows["effects"].append(dict(**run, panel=p, **e, both_panels=all(x["passes"] for x in pair)))
        for p, tests in zip(PANELS, paired, strict=True):
            part = item["scores"][p]
            label = dict(**run, panel=p)
            for e in tests:
                rows["overlap"].append(dict(**label, **diagnosis(part, e)))
            rows["programs"].extend(dict(**label, **r) for r in program_rows(part))
            rows["transitions"].extend(dict(**label, **r) for r in transitions(part))
            for key in ("replay_s", "exchange_s"):
                timing[p+"_"+key] = part[key]
            timing[p+"_conditions_s"] = sum(part["seconds"].values())
        rows["timing"].append(timing)
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("end", type=int, choices=STEPS)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    for name, records in tables(args.folder, args.end).items():
        path = args.folder/(name+".csv")
        payload = csv_bytes(records)
        if args.write:
            with path.open("xb") as f:
                f.write(payload)
        require(path.read_bytes() == payload, "Changed "+name)
        print(name, len(records))


if __name__ == "__main__":
    main()
