"""Compare the five single-read histories without counting the common start twice."""

import json

from sss.suites.ascii_school.reader_substeps_order import COMMON, SEEDS, blocks
from .reader_substeps import require, verify
from .reader_substeps_field_summary import table
from .reader_substeps_order_cost import ROOT, audit
from .reader_substeps_summary import milestones, read


def align(original, extra):
    require(tuple(original) == SEEDS and tuple(extra) == blocks()[:2], "Missing initializations")
    history = {(s, s): v for s, v in original.items()}
    for (init, stream, phase, end), new in extra.items():
        own = original[init]
        reference = original[stream]
        cfg = new["design"]
        require(cfg["block"] == [init, stream, phase, end]
                and cfg["initial"] == own["design"]["initial"]
                and own["rows"][0]["scores"] == new["rows"][0]["scores"]
                and own["design"]["order"] != cfg["order"] == reference["design"]["order"]
                and all(own["design"][k] == cfg[k] == reference["design"][k] for k in
                        ("panels", "practice", "steps", "torch", "parameters", "tokens", "arch", "device")),
                "Different initial responses or exposure")
        history[init, stream] = new
    require(len({history[seed, COMMON]["sha256"] for seed in SEEDS}) == 3, "Repeated weights")
    return history


def report(clocks):
    new, costs = audit(clocks)
    original = {s: verify(json.loads((ROOT / f"public-{s}-packet-staged.json").read_bytes())) for s in SEEDS}
    runs = align(original, new)
    curves, summary, pairs, controls, loops = [], [], [], [], []
    for (init, stream), obj in runs.items():
        rows = obj["rows"]
        points = milestones(rows)
        for row in rows:
            fresh = read(row, "fresh")
            curves.append((init, stream, row["step"], read(row, "practice")["stages"][-1]["exact"],
                           fresh["stages"][-1]["exact"], fresh["membership"]["strict"],
                           fresh.get("change", {}).get("retained", "—")))
        row = rows[-1]
        fresh = read(row, "fresh")
        summary.append((init, stream, points["fit"] or "—", points["retained"] or "—", points["sustained"],
                        points["delayed"], read(row, "validation")["change"]["retained"],
                        fresh["change"]["retained"], fresh["change"]["lost"], fresh["change"]["gained"]))
        last = fresh["stages"][-1]
        edits = last["edits"]
        pairs.append((init, stream, last["parts"]["row"], last["parts"]["symbol"], last["stop"],
                      last["exact"], *(edits[k]["both"] for k in ("key", "first", "order", "alternative")),
                      last["strict"], f'{last["margin"]:.3f}'))
        controls.append((init, stream, *(fresh["controls"][key]["strict"] for key in
                                        ("solver", "blind", "constant", "identity", "shifted"))))
        panel = row["scores"]["fresh"]
        for program in ("familiar", "omitted"):
            reuse = panel["reuse"]["26"]
            native = panel["native"]["cells"][program]["stages"][-1]
            loops.append((init, stream, program, native["exact"], native["strict"],
                          reuse["free"][program]["strict"], reuse["shift"][program]["exact"],
                          reuse["original"][program]["exact"]))
    return dict(
        milestones=table("Init|Stream|Fit|Gate|Sustained|Delayed|Validation kept|Fresh kept|Lost|Gained", summary),
        answers=table("Init|Stream|Row|Symbol|Stop|Exact|Key|Operation|Reorder|Alternative|Strict|Margin", pairs),
        controls=table("Init|Stream|Solver|Blind|Constant|Identity|Shifted", controls),
        loops=table("Init|Stream|Orders|Native exact|Native strict|Supplied strict|Shift exact|Start exact", loops),
        costs=costs,
        curves=table("Init|Stream|Update|Practice|Fresh|Fresh strict|Fresh kept", curves),
    )


if __name__ == "__main__":
    for key, value in report(json.loads((ROOT/"order-cost-12288.json").read_bytes())).items():
        print(key, value, sep="\n")
