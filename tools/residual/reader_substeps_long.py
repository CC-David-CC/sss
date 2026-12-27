"""Check every isolated field continuation against its complete preceding reading."""

import argparse
import json
from math import isfinite

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS
from sss.suites.ascii_school.reader_substeps_long import ANCHORS, FIELD_STEPS, field_plan
from .reader_substeps import require
from .reader_substeps_compare import check_panels
from .reader_substeps_fields import ROOT, practice_pin
from .reader_substeps_field_summary import table
from .reader_substeps_p4 import load as address


def without_changes(value):
    """Replay has no preceding within-segment comparison."""
    if isinstance(value, list):
        return [without_changes(x) for x in value]
    if isinstance(value, dict):
        return {k: without_changes(v) for k, v in value.items() if k != "change"}
    return value


def verify(run, previous, seed, start):
    cfg, archive = run["design"], run["archive"]
    old, last = previous["design"], previous["rows"][-1]
    require(archive["aggregate"] == digest({k: v for k, v in run.items() if k != "archive"})
            and archive["sha256"] == run["sha256"] != previous["sha256"]
            and len(bytes.fromhex(run["sha256"])) == 32 and 365000000 < archive["size"] < 400000000
            and archive["seconds"] > 0, "Changed readback")
    end, = FIELD_STEPS[start]
    require(cfg["schedule"] == "p4_fields" and cfg["start"] == last["step"] == start
            and old["schedule"] == ("p4_resume" if start == 12288 else "p4_fields")
            and cfg["steps"] == [end] and cfg["tokens"] == 3072*800
            and cfg["seed"] == seed and cfg["parent"] == previous["sha256"]
            and cfg["anchor"] == ANCHORS[seed] == (previous["sha256"] if start == 12288 else old["anchor"])
            and all(cfg[k] == old[k] for k in ("initial", "cell", "arch", "parameters", "torch", "device",
                                                "panels", "practice", "root", "seed", "mini"))
            and cfg["fields"] == practice_pin() and cfg["order"] == digest(field_plan(seed)[:end])
            and cfg["restart"]["split"] == start+1 and cfg["restart"]["step"] == start+2
            and len(bytes.fromhex(cfg["restart"]["model"])) == 32
            and cfg["restart"]["model"] != last["model"], "Unmatched trajectory")
    require(run["boundary"] == without_changes(last["scores"]), "Changed boundary")
    row, = run["rows"]
    require(row["step"] == end and len(bytes.fromhex(row["model"])) == 32
            and len(row["interval"]) == 7 and all(map(isfinite, row["interval"]))
            and all(run[k] > 0 for k in ("setup_s", "restore_s", "boundary_s", "split_s", "peak", "save_s"))
            and row["probe_s"] > 0 and 0 < row["train_s"] < row["elapsed"] <= run["elapsed"],
            "Invalid time or reading")
    check_panels(row["scores"], run["boundary"], run["boundary"], True)
    return run


def load(end):
    require(end-3072 in FIELD_STEPS, "Unknown field block")
    previous = {seed: segments[-1] for seed, segments in address().items()}
    blocks = {seed: [] for seed in SEEDS}
    for start in range(12288, end, 3072):
        records = (ROOT/f"p4-{start+3072}.jsonl").read_bytes().splitlines()
        for seed, line in zip(SEEDS, records, strict=True):
            require(not any(t in line for t in (b'"groups"', b'"outputs"', b'/mnt/', b'/home/', b'.fifo')),
                    "Private recording")
            current = verify(json.loads(line), previous[seed], seed, start)
            blocks[seed].append(current)
            previous[seed] = current
    return blocks


def milestones(rows):
    """Require consecutive practice readings and actual retained validation groups."""
    fit, first_gate = None, None
    prior_fit = prior_low = lag = sustained = False
    previous = 0
    for i, (step, both, strict, fresh_kept, replay_kept) in enumerate(rows, 1):
        require(step == 12288+i*3072 and step <= 49152 and 0 <= both <= 1424
                and 0 <= strict <= 1072 and max(0, previous+strict-1072) <= fresh_kept <= min(previous, strict)
                and 0 <= replay_kept <= 1054,
                "Missing or incompatible reading")
        fitted = 100*both >= 95*1424
        low = 2*strict < 1072
        if fit is None and fitted and prior_fit:
            fit = step
            lag = prior_low and low
        gate = 10*fresh_kept >= 9*1072 and 10*replay_kept >= 9*1054
        if first_gate is None and gate:
            first_gate = step
            sustained = True
        if first_gate and not gate:
            sustained = False
        prior_fit, prior_low = fitted, low
        previous = strict
    delayed = None
    if len(rows) == len(FIELD_STEPS):
        delayed = bool(fit and lag and first_gate and first_gate >= fit+6144 and sustained)
    return fit, first_gate, delayed


def report(blocks):
    require(tuple(blocks) == SEEDS and len({len(v) for v in blocks.values()}) == 1, "Incomplete cohort")
    readings, rates, stages, timing, gates = [], [], [], [], []
    for seed, runs in blocks.items():
        series = []
        for run in runs:
            row, = run["rows"]
            step, data = row["step"], row["scores"]
            panel = data["fresh"]
            fit, replay, fresh = (data[k]["selection"]["conflict"] for k in ("practice", "validation", "fresh"))
            delta = fresh["change"]
            series.append((step, fit["both"], fresh["membership"]["strict"],
                           delta["retained"], replay["change"]["retained"]))
            readings.append((seed, step, fit["both"], replay["membership"]["strict"], replay["change"]["retained"],
                             fresh["changed"], fresh["both"], fresh["membership"]["strict"],
                             delta["retained"], delta["lost"], delta["gained"]))
            for prompt in ("26", "29", "30"):
                cell = panel["fields"][prompt]
                q = cell["stages"][-1]
                stages.append((seed, step, prompt, *(v["native"][0] for v in cell["stages"]),
                               q["parts"]["symbol"], q["stop"], q["exact"], q["strict"],
                               q["edits"]["key"]["both"], q["edits"]["order"]["both"],
                               q["parts"]["pairs"]["order"]["symbol_flips"]))
            path = panel["reuse"]["30"]
            rates.append((seed, step, panel["fields"]["26"]["change"]["retained"],
                          panel["selection"]["coincide"]["both"],
                          *(path[k]["omitted"]["exact"] for k in ("free", "shift", "original")),
                          path["free"]["omitted"]["membership"]["strict"],
                          panel["native"]["cells"]["omitted"]["membership"]["strict"]))
            costs = [run[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s")]
            costs.extend([row["train_s"], row["probe_s"], run["save_s"], run["elapsed"]])
            timing.append((seed, step, *(f"{v:.2f}" for v in costs), run["archive"]["seconds"]))
        fit_at, passed, delayed = milestones(series)
        gates.append((seed, fit_at or "—", passed or "—", "Pending" if delayed is None else str(delayed)))
    return dict(gates=table("Seed|First fit pair ends|First retained gate|Delayed", gates),
                readings=table("Seed|Step|Fit|Replay|Kept|Changed|Both|Fresh strict|Kept|Lost|New", readings),
                stages=table("Seed|Step|Prompt|2|4|6|8|Symbol|Stop|Exact|Strict|Key pair|Order pair|Order flips", stages),
                rates=table("Seed|Step|V kept|Ties|Final|Shift|Start|Path strict|Native strict", rates),
                timing=table("Seed|Step|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive", timing))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int)
    print("\n\n".join(report(load(parser.parse_args().end)).values()))
