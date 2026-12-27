"""Compare field selection after changing practice order from the first update."""

import json

from sss.suites.ascii_school.reader_substeps_order import FIELD_PINS, SEEDS, blocks
from .reader_substeps import SIZES, require
from .reader_substeps_field_summary import load, table
from .reader_substeps_fields import parent
from .reader_substeps_order_cost import ROOT, audit
from .reader_substeps_order_prefix import align
from .reader_substeps_selection import partition


def histories(original, extra):
    """Join the same five starts used for the single-read comparison."""
    require(tuple(original) == SEEDS and tuple(extra) == blocks()[:4], "Incomplete field comparison")
    require(all(original[s]["sha256"] == FIELD_PINS[s] for s in SEEDS), "Changed field reference")
    starts = align({s: parent(s) for s in SEEDS}, {b: extra[b] for b in blocks()[:2]})
    fields = {(s, s): v for s, v in original.items()}
    for b in blocks()[2:4]:
        fields[b[:2]] = extra[b]
    require(fields.keys() == starts.keys() and len({r["sha256"] for r in fields.values()}) == 5,
            "Duplicate or missing reader")
    for (init, stream), field in fields.items():
        cfg = field["design"]
        start = starts[init, stream]
        ref = original[stream]["design"]
        require(cfg["seed"] == init and cfg["initial"] == original[init]["design"]["initial"]
                and cfg["parent"] == start["sha256"] and cfg["boundary"] == start["rows"][-1]["model"]
                and all(cfg[k] == ref[k] for k in ("order", "panels", "practice", "fields", "steps",
                                                   "parameters", "arch", "tokens", "torch", "device")),
                "Different stream or prefix")
    return fields


def report(clocks):
    require(clocks[:2] == json.loads((ROOT/"order-cost-12288.json").read_bytes()), "Changed prefix clock")
    extra, costs = audit(clocks)
    runs = histories(load(), extra)
    selection, partitions, paths, answers, checks, curves, edits = [], [], [], [], [], [], []
    gates = []
    for key, run in runs.items():
        for row in run["rows"]:
            scores = row["scores"]
            value = scores["fresh"]["fields"]["26"]
            d = value["change"]
            curves.append((*key, row["step"], scores["practice"]["fields"]["26"]["stages"][-1]["exact"],
                           value["membership"]["strict"], d["retained"], d["lost"], d["gained"]))
        scores = run["rows"][-1]["scores"]
        for split in SIZES:
            panel = scores[split]
            c = panel["selection"]["conflict"]
            d = c["change"]
            selection.append((*key, split, c["n"], c["changed"], c["both"], c["membership"]["strict"],
                              d["retained"], d["lost"], d["gained"]))
        for kind in ("familiar", "omitted"):
            for prompt in ("26", "30", "native"):
                counts = []
                for split in ("validation", "fresh"):
                    panel = scores[split]
                    cell = (panel["native"]["cells"][kind] if prompt == "native"
                            else panel["reuse"][prompt]["free"][kind])
                    counts.append((cell["membership"]["n"], cell["membership"]["strict"], cell["change"]["retained"]))
                require(counts[0][0] == counts[1][0], "Different group counts")
                gates.append((*key, kind, prompt, counts[0][0], counts[0][1], counts[0][2],
                              counts[1][1], counts[1][2], all(10*kept >= 9*n for n, _, kept in counts)))
        fresh = scores["fresh"]
        partitions.append((*key, *partition(fresh, SIZES["fresh"], False), *partition(fresh, SIZES["fresh"], True)))
        for prompt in ("26", "29", "30"):
            cell = fresh["fields"][prompt]
            last = cell["stages"][-1]
            location = cell["block4"]
            answers.append((*key, prompt, scores["practice"]["fields"][prompt]["stages"][-1]["exact"],
                            location["right"], location["right_exact"], location["missed_exact"], last["parts"]["symbol"],
                            last["stop"], last["exact"], last["strict"], f'{last["margin"]:.3f}'))
            checks.append((*key, prompt, *(cell["controls"][k]["strict"] for k in
                                            ("solver", "blind", "constant", "identity", "shifted"))))
            edits.append((*key, prompt, *(n for k in ("key", "first", "order", "alternative")
                                          for n in (last["edits"][k]["both"], last["parts"]["pairs"][k]["symbol_flips"]))))
        for kind in ("familiar", "omitted"):
            native = fresh["native"]["cells"][kind]["stages"][-1]
            modes = fresh["reuse"]["30"]
            free = modes["free"][kind]
            paths.append((*key, kind, native["exact"], native["strict"], free["first"], free["both"],
                          free["membership"]["strict"], modes["shift"][kind]["exact"], modes["original"][kind]["exact"]))
    return dict(
        selection=table("Init|Stream|Panel|N|Flips|Both|Strict|Kept|Lost|New", selection),
        partitions=table("Init|Stream|Both|D only|K only|Neither|Strict both|D only|K only|Neither", partitions),
        answers=table("Init|Stream|Prompt|Fit|Row|Row and exact|Miss and exact|Symbol|Stop|Exact|Strict|Margin", answers),
        checks=table("Init|Stream|Prompt|Solver|Blind|Constant|Identity|Shifted", checks),
        edits=table("Init|Stream|Prompt|Key both|Flips|Op both|Flips|Order both|Flips|Alt both|Flips", edits),
        paths=table("Init|Stream|Orders|Native exact|Strict|First|Both|Loop strict|Shift|Start", paths),
        gates=table("Init|Stream|Orders|Mode|N|Validation|Kept|Fresh|Kept|Pass", gates),
        curves=table("Init|Stream|Update|Fit|Fresh strict|Kept|Lost|New", curves),
        costs=costs,
    )


if __name__ == "__main__":
    print("\n\n".join(report(json.loads((ROOT/"order-cost-24576.json").read_bytes())).values()))
