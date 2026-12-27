"""Rebuild the first composition block from the matched field checkpoints."""

import json

from sss.suites.ascii_school.reader_address import SEEDS
from .reader_ba_diagnostic import locations
from .reader_substeps_compare import verify
from .reader_substeps_field_summary import load as fields, table
from .reader_substeps_fields import ROOT, require


def load():
    return {seed: verify(json.loads((ROOT/f"compare-{seed}-packet-staged-36864.json").read_bytes()), parent)
            for seed, parent in fields().items()}


def report(runs):
    require(tuple(runs) == SEEDS and all(r["design"]["seed"] == s and
            r["design"]["start"] == 24576 and r["design"]["arch"] == "packet" and
            r["design"]["schedule"] == "staged" for s, r in runs.items()), "Wrong cohort")
    values, native, edits, location, control, timing = [], [], [], [], [], []
    reuse, passes, losses = [], [], []
    for seed in SEEDS:
        run = runs[seed]
        for row in run["rows"]:
            panel = row["scores"]["fresh"]
            v = panel["fields"]["26"]
            q = v["stages"][-1]
            values.append((seed, f'{row["step"]:,}', f'{row["interval"]["C"]["mean"][0]:.3f}',
                           v["block4"]["right"], q["parts"]["symbol"], q["stop"], q["exact"], q["strict"],
                           v["change"]["lost"], q["common"]["distinct"], q["common"]["most_common"]))
        final = run["rows"][-1]["scores"]
        panel = final["fresh"]
        for stage, depth in zip(panel["fields"]["26"]["stages"], (2, 4, 6, 8), strict=True):
            p = stage["parts"]
            passes.append((seed, depth, p["key"], p["operation"], p["row"], stage["helper"][0],
                           stage["exact"], f'{stage["margin"]:.3f}', p["pairs"]["order"]["symbol_flips"]))
        for split, scores in final.items():
            losses.append((seed, split, *(scores["fields"][p]["stages"][-1]["exact"] for p in ("26", "29", "30")),
                           scores["selection"]["conflict"]["change"]["lost"],
                           *(scores["reuse"][p]["free"]["omitted"]["change"]["lost"] for p in ("26", "30"))))
        for name in ("familiar", "omitted"):
            for prompt, arms in panel["reuse"].items():
                path = arms["free"][name]
                reuse.append((seed, name, prompt, path["valid"], path["first"], path["exact"],
                              path["both"], path["lost_after_first"], path["membership"]["strict"],
                              arms["shift"][name]["exact"], arms["original"][name]["exact"]))
            for split in ("practice", "validation", "fresh"):
                cell = final[split]["native"]["cells"][name]
                delta = cell["change"]
                q = cell["stages"][-1]
                native.append((seed, name, split, cell["membership"]["n"], q["exact"], q["strict"],
                               delta["retained"], delta["lost"], delta["gained"]))
            cell = final["fresh"]["native"]["cells"][name]
            q = cell["stages"][-1]
            v = q["edits"]
            edits.append((seed, name, *(x for k in ("key", "first", "second", "order", "alternative")
                                        for x in (v[k]["both"], v[k]["flips"]))))
            a, b = (locations(cell, k) for k in ("native", "helper"))
            location.append((seed, name, a["first"], a["second"], a["both"], a["exact_both"],
                             b["first"], b["second"], q["stop"], f'{q["margin"]:.3f}'))
            checks = cell["controls"]
            control.append((seed, name, *(checks[k]["exact"] for k in
                                 ("solver", "constant", "blind", "shifted", "identity", "first", "last",
                                  "fixed", "reversed")), checks["reversed"]["strict"]))
        costs = [run[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s")]
        costs.extend((run["rows"][-1]["train_s"], sum(r["probe_s"] for r in run["rows"]),
                      run["save_s"], run["elapsed"], run["archive"]["seconds"]))
        timing.append((seed, *(f"{t:.3f}" for t in costs)))
    return dict(values=table("Seed|Updates|C answer loss|Row|Symbol|Stop|Exact|Strict|Lost|Distinct|Mode", values),
                passes=table("Seed|Block|Key|Operation|Row|Trace|Exact|Margin|Order flips", passes),
                losses=table("Seed|Panel|Value|Destination|Next key|Conflict lost|V path lost|Key path lost", losses),
                reuse=table("Seed|Programs|Prompt|Valid|First|Final|Both|Lost|Strict|Shift|Original key", reuse),
                native=table("Seed|Programs|Panel|N|Exact|Strict|Kept|Lost|New", native),
                edits=table("Seed|Programs|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips", edits),
                location=table("Seed|Programs|Row 1|Row 2|Both|Exact on both|Trace 1|Trace 2|Stop|Margin", location),
                control=table("Seed|Programs|Solver|Constant|Masked|Shifted|Identity|First|Last|AB|Reverse|Reverse strict", control),
                timing=table("Seed|Setup|Restore|Replay|Split|Training|Probes|Save|Elapsed|Archive", timing))


if __name__ == "__main__":
    print("\n\n".join(report(load()).values()))
