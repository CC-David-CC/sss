"""Rebuild the aggregate tables for the three staged packet field blocks."""

import json

from sss.suites.ascii_school.reader_address import SEEDS
from .reader_substeps_fields import ROOT, STEPS, parent, require, verify


def load():
    cohort = {}
    for seed in SEEDS:
        report = ROOT/f"fields-{seed}-packet-staged.json"
        cohort[seed] = verify(json.loads(report.read_bytes()), parent(seed))
    return cohort


def table(header, rows):
    columns = header.split("|")
    lines = ["|"+header+"|", "|"+"---:|"*len(columns)]
    for row in rows:
        require(len(row) == len(columns), "Mismatched columns")
        lines.append("|"+"|".join(map(str, row))+"|")
    return "\n".join(lines)


def summaries(cohort):
    require(tuple(cohort) == SEEDS and all(s == r["design"]["seed"] for s, r in cohort.items()),
            "Require all three ordered seeds")
    reads, fields, selection, edits, paths, native, timings = [], [], [], [], [], [], []
    for seed, result in cohort.items():
        rows = result["rows"]
        for step, row in zip(STEPS, rows, strict=True):
            v = row["scores"]["fresh"]["fields"]["26"]
            delta = v["change"]
            reads.append((seed, f"{step:,}", row["scores"]["practice"]["fields"]["26"]["stages"][-1]["exact"],
                          row["scores"]["validation"]["fields"]["26"]["membership"]["strict"],
                          v["membership"]["strict"], delta["retained"], delta["lost"], delta["gained"]))
        final = rows[-1]["scores"]
        for split in ("practice", "validation", "fresh"):
            panel = final[split]
            conflict, same = (panel["selection"][k] for k in ("conflict", "coincide"))
            selection.append((seed, split, conflict["n"], conflict["changed"], conflict["both"],
                              conflict["membership"]["strict"], conflict["agree"], same["n"], same["both"]))
        panel = final["fresh"]
        for prompt in ("26", "29", "30"):
            value = panel["fields"][prompt]
            last = value["stages"][-1]
            parts = last["parts"]
            fields.append((seed, prompt, final["practice"]["fields"][prompt]["stages"][-1]["exact"],
                           value["block4"]["right"], parts["symbol"], last["stop"], last["exact"],
                           last["strict"], f'{last["margin"]:.3f}'))
            changes = last["edits"]
            edits.append((seed, prompt, *(x for k in ("key", "first", "order", "alternative") for x in
                          (changes[k]["both"], parts["pairs"][k]["symbol_flips"]))))
        for name in ("familiar", "omitted"):
            cell = panel["native"]["cells"][name]
            loc = cell["dependency"]["native"]
            both = loc["both"]["n"]
            last = cell["stages"][-1]
            native.append((seed, name, cell["membership"]["n"], both+loc["second_miss"]["n"], both,
                           last["exact"], last["edits"]["order"]["both"], last["strict"]))
            for k in ("26", "30"):
                controls = panel["reuse"][k]
                path = controls["free"][name]
                delta = path["change"]
                paths.append((seed, name, k, path["valid"], path["first"], path["both"],
                              path["membership"]["strict"], delta["retained"], delta["lost"], delta["gained"],
                              controls["shift"][name]["exact"], controls["original"][name]["exact"]))
        costs = [result[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s")]
        costs.extend((rows[-1]["train_s"], sum(r["probe_s"] for r in rows), result["save_s"],
                      result["elapsed"], result["archive"]["seconds"]))
        timings.append((seed, *(f"{t:.3f}" for t in costs)))
    return {
        "selection": table("Seed|Panel|Conflicts|Flips|Both|Strict|Agree|Ties|Tie both", selection),
        "fields": table("Seed|Prompt|Fit|Row|Symbol|Stop|Exact|Strict|Margin", fields),
        "edits": table("Seed|Prompt|Key both|Flips|Op both|Flips|Order both|Flips|Alt both|Flips", edits),
        "reuse": table("Seed|Programs|Prompt|Valid|First|Both|Strict|Kept|Lost|New|Shift|Start", paths),
        "native": table("Seed|Programs|N|Row 1|Both rows|Exact|Order both|Strict", native),
        "reads": table("Seed|Updates|Fit|Validation|Fresh|Kept|Lost|New", reads),
        "times": table("Seed|Setup|Restore|Replay|Split|Training|Probes|Save|Elapsed|Archive", timings),
    }


if __name__ == "__main__":
    print("\n\n".join(summaries(load()).values()))
