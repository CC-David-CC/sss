"""Audit the practice-order trajectories at the two continuation milestones."""

import argparse
import json
from pathlib import Path

from sss.suites.ascii_school.reader_substeps_order import COMMON, SEEDS, grid
from .reader_ba_diagnostic import locations
from .reader_compose import check_score
from .reader_substeps import SIZES, require
from .reader_substeps_control_pairs import EDITS
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_lag_panels import overlap
from .reader_substeps_order_cost import ROOT
from .reader_substeps_order_pairs import WIDTHS
from .reader_substeps_order_replay import READINGS, comparisons, histories
from .reader_substeps_trajectories import retained


def location_counts(cell, n):
    """Partition stopped answers while leaving symbol-only misses bounded."""
    last = cell["stages"][-1]
    check_score(last, n, False)
    strict = last["strict"]
    require(cell["membership"] == dict(n=n, strict=strict), "Different request population")
    exact, stop = last["exact"], last["stop"]
    raw, trace = (locations(cell, k) for k in ("native", "helper"))
    require(0 <= exact <= stop <= n, "Invalid stop count")
    low, high = overlap(n, exact, strict, {k: last["edits"][k]["both"] for k in EDITS})
    return dict(total=n, exact=exact, strict=strict, **cell["change"], stop=stop,
                symbol_min=exact, symbol_max=exact+n-stop, first=raw["first"], second=raw["second"],
                both=raw["both"], joint=raw["exact_both"], exact_elsewhere=exact-raw["exact_both"],
                trace_first=trace["first"], trace_second=trace["second"],
                margin=last["margin"], distinct=last["common"]["distinct"],
                most_common=last["common"]["most_common"], key_order_min=low, key_order_max=high,
                **{e+"_"+k: last["edits"][e][k] for e in EDITS for k in ("both", "flips")})


def diagnoses(scores, family):
    """Keep all positive and negative controls and both free single-read loops."""
    controls = scores["native"]["cells"][family]["controls"]
    kinds = ("solver", "constant", "blind", "shifted", "identity", "first", "last", "fixed", "reversed")
    return dict(**{kind+"_"+metric: controls[kind][metric] for kind in kinds for metric in ("exact", "strict")},
                **{k+"_"+arm: scores["reuse"][k][arm][family]["membership"]["strict"]
                   for k in ("26", "30") for arm in ("free", "shift", "original")})


def readings(cell, chain):
    """Preserve each single-read probe and all three full assessment panels."""
    init, stream, phase = cell
    rows, skills, controls, gates = [], [], [], []
    for block in chain:
        current = block["rows"][-1]
        boundary = current["step"]
        for row in block["rows"]:
            for split, scores in row["scores"].items():
                identity = dict(init=init, stream=stream, phase=phase, step=row["step"], panel=split)
                fields = scores["fields"]
                v = fields["26"]
                skills.append(dict(**identity, n=SIZES[split], value=v["membership"]["strict"],
                                   kept=v["change"]["retained"], gained=v["change"]["gained"],
                                   lost=v["change"]["lost"],
                                   **{k: fields[k]["membership"]["strict"] if k in fields else None
                                      for k in ("29", "30")}))
                if row["step"] != boundary:
                    continue
                for family, width in WIDTHS.items():
                    data = scores["native"]["cells"][family]
                    key = dict(**identity, orders=family)
                    rows.append(dict(**key, **location_counts(data, SIZES[split]//24*width)))
                    selection = scores["selection"]["conflict"]["membership"]
                    controls.append(dict(**key, selection=selection["strict"], eligible=selection["n"],
                                         **diagnoses(scores, family)))
        gates.append(dict(init=init, stream=stream, phase=phase, step=boundary,
                          **{k: retained(current["scores"], k) for k in WIDTHS}))
    return rows, skills, controls, gates


def persistence(runs, proof):
    checked = comparisons(runs, proof)
    outcomes, paired = [], []
    for entry in proof["pairs"]:
        init, stream, phase = cell = tuple(entry["cell"])
        for panel, n in SIZES.items():
            for family, width in WIDTHS.items():
                key = dict(init=init, stream=stream, panel=panel, orders=family)
                result = checked[cell, panel, family]
                counts = entry["counts"][panel][family]["pair"]
                paired.append(dict(**key, phase=phase, n=n//24*width, **counts,
                                   tied=n//24-counts["up"]-counts["down"],
                                   **{k: result[k] for k in ("change", "points", "sd")}))
                for arm, offset in (("base", 0), ("shifted", phase)):
                    if arm == "base" and phase == 2:
                        continue
                    stats = result[arm]
                    rate = stats["both"]/stats["start"] if stats["start"] else None
                    outcomes.append(dict(**key, phase=offset, n=n//24*width, **stats, fraction=rate))
    require(len(outcomes) == 90 and len(paired) == 60, "Missing comparison")
    return outcomes, paired


def common(rows, names):
    """Rows and columns share seeds and prefixes. Never pool them as replications."""
    result = []
    for panel in SIZES:
        for family in WIDTHS:
            selected = [r for r in rows if r["stream"] == COMMON and r["panel"] == panel and r["orders"] == family]
            for metric in names:
                totals = {(r["init"], COMMON, r["phase"]): r[metric] for r in selected}
                require(len(selected) == 9, "Expected one full common grid")
                n = SIZES[panel]//24*WIDTHS[family]
                require(all(type(x) is int and 0 <= x <= n for x in totals.values()), "Invalid group count")
                # The original grid routine limits counts to the fresh familiar panel.
                for init in SEEDS:
                    for phase in range(3):
                        row = [totals[init, COMMON, p] for p in range(3)]
                        column = [totals[s, COMMON, phase] for s in SEEDS]
                        result.append(dict(panel=panel, orders=family, metric=metric, n=n, init=init, phase=phase,
                                           count=row[phase], row_mean=sum(row)/3, column_mean=sum(column)/3,
                                           low=min(column), high=max(column), overall=sum(totals.values())/9))
    return result


def report(runs, end, proof=None):
    require(end in READINGS[2:] and tuple(runs) == grid(), "Unregistered endpoint or grid")
    require((proof is None) == (end != READINGS[-1]), "Require four observations for survival")
    outputs = dict(readings=[], skills=[], controls=[], gates=[])
    for cell, chain in runs.items():
        require([r["rows"][-1]["step"] for r in chain] == [s for s in READINGS if s <= end],
                "Missing boundaries")
        for target, rows in zip(outputs.values(), readings(cell, chain), strict=True):
            target.extend(rows)
    final = [r for r in outputs["readings"] if r["step"] == end]
    outputs["common"] = common(final, ("exact", "strict", "retained"))
    if proof is not None:
        outcomes, paired = persistence(runs, proof)
        outputs.update(survival=outcomes, pairs=paired, common_survival=common(outcomes, ("both",)))
    return outputs


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("end", type=int, choices=READINGS[2:])
    p.add_argument("--pairs", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    proof = json.loads(args.pairs.read_bytes()) if args.pairs else None
    records = report(histories(args.end), args.end, proof)
    dest = args.out or ROOT/f"order-outcomes-{args.end}"
    if args.write:
        dest.mkdir(exist_ok=False)
    for name, rows in records.items():
        path = dest/(name+".csv")
        raw = csv_bytes(rows)
        if args.write:
            with path.open("xb") as f:
                f.write(raw)
        require(path.read_bytes() == raw, "Changed "+name)
        print(name, len(rows))
