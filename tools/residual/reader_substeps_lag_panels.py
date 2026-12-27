"""Track sensitivity to changed keys and robustness to shuffling after practice fit."""

import argparse
import json

from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_ba_diagnostic import locations
from .reader_compose import check_score
from .reader_substeps import SIZES, require
from .reader_substeps_control_pairs import EDITS
from .reader_substeps_field_summary import table
from .reader_substeps_lag import FIRST, MILESTONES, STEP
from .reader_substeps_lag_groups import ROOT, histories, measure
from .reader_substeps_program import joint, retained, span
from .reader_substeps_trajectories import retained as six_gate


def overlap(n, exact, strict, pairs):
    """Bound the original + changed key + row shuffle, holding both operations fixed."""
    require(type(exact) is int and type(strict) is int and set(pairs) == set(EDITS)
            and all(type(x) is int and strict <= x <= exact for x in pairs.values()), "Bad edit counts")
    low, high = joint(n, exact, pairs["key"], pairs["order"], strict)
    # Every three-view pass outside the strict set missed at least one remaining edit.
    misses = sum(exact-pairs[k] for k in ("first", "second", "alternative"))
    high = min(high, strict+misses)
    require(low <= high, "Inconsistent six-view overlap")
    return low, high


def continuity(n, limits, strict, changes, continuous):
    """Bound three-view passes at every boundary from first fit, including the anchor."""
    require(len(limits) == len(strict) == len(changes)+1 >= 3 and type(continuous) is int
            and 0 <= continuous <= min(changes), "Missing or invalid suffix")
    adjacent = [retained(n, limits[i], limits[i+1], strict[i], strict[i+1], kept)
                for i, kept in enumerate(changes)]
    # An item missed at least once if it missed any specific reading or adjacent pair.
    # Every continuous three-view pass outside continuous strict needs a non-strict
    # three-view success at some reading. Charge at most the sum of these counts.
    lo = max(continuous, n-sum(n-a for a, _ in limits))
    hi = min(min(b for _, b in adjacent),
             continuous+sum(b-s for (_, b), s in zip(limits, strict, strict=True)))
    require(lo <= hi, "Inconsistent continuity")
    return lo, hi


def panel(cells, n, start, record):
    """Use the same fit anchor for every split and family, even after fit breaks."""
    exacts, strict, limits, changes = [], [], [], []
    for i, cell in enumerate(cells):
        q = cell["stages"][-1]
        check_score(q, n, False)
        require(cell["membership"] == dict(n=n, strict=q["strict"]), "Different populations")
        pairs = {e: q["edits"][e]["both"] for e in EDITS}
        limits.append(overlap(n, q["exact"], q["strict"], pairs))
        strict.append(q["strict"])
        d = cell["change"]
        both = "—"
        if i:
            changes.append(d["retained"])
            both = span(retained(n, *limits[-2:], *strict[-2:], changes[-1]))
        exacts.append((FIRST+i*STEP, n, q["exact"], pairs["key"], pairs["order"],
                       span(limits[-1]), strict[-1], both, d["retained"], d["lost"], d["gained"]))
    enough = start is not None and len(cells)-start >= 3
    require(enough == (record is not None), "Different follow-up")
    result = None
    if enough:
        result = continuity(n, limits[start:], strict[start:], changes[start:], record["continuous"])
    return exacts, result


def summarize(runs, summaries, end):
    require(end in MILESTONES and tuple(runs) == SEEDS and set(summaries) == set(SEEDS),
            "Require a registered complete cohort")
    curves, robust, paths, edits, skills, controls = [], [], [], [], [], []
    for seed, blocks in runs.items():
        require(blocks[-1]["rows"][-1]["step"] == end and
                all(b["design"]["seed"] == seed for b in blocks), "Wrong reader")
        verified = measure(blocks, saved=summaries[seed])
        anchor = verified["lag"]["first_fit"]
        start = (anchor-FIRST)//STEP if anchor else None
        scores = [b["rows"][-1]["scores"] for b in blocks]
        for split, size in SIZES.items():
            for name, width in (("familiar", 36), ("omitted", 12)):
                cells = [p[split]["native"]["cells"][name] for p in scores]
                record = verified["counts"][split+"/"+name]
                rows, bound = panel(cells, size//24*width, start, record)
                curves.extend((seed, split, name, *r) for r in rows)
                values = (("—",)*5 if record is None else
                          (span(bound), *(record[k] for k in ("continuous", "returned", "gained", "absent"))))
                robust.append((seed, split, name, anchor or "—", *values))
        for block, point in zip(blocks, scores, strict=True):
            step = block["rows"][-1]["step"]
            fresh = point["fresh"]
            skills.append((seed, step, fresh["fields"]["26"]["membership"]["strict"],
                           fresh["selection"]["conflict"]["membership"]["strict"],
                           *(fresh["reuse"][key]["free"][name]["membership"]["strict"]
                             for key in ("26", "30") for name in ("familiar", "omitted"))))
            for name in ("familiar", "omitted"):
                cell = fresh["native"]["cells"][name]
                q = cell["stages"][-1]
                native, trace = (locations(cell, k) for k in ("native", "helper"))
                paths.append((seed, step, name, native["first"], native["second"], native["both"],
                              native["exact_both"], trace["first"], trace["second"], q["stop"], q["exact"]))
                edits.append((seed, step, name, f'{q["margin"]:.3f}',
                              *(q["edits"][k][key] for k in EDITS for key in ("both", "flips"))))
                controls.append((seed, step, name, *(cell["controls"][k]["exact"] for k in
                                 ("solver", "constant", "blind", "shifted", "identity", "first", "last",
                                  "fixed", "reversed")), six_gate(point, name) if step > FIRST else '—'))
    return {
        "continuous": table("Seed|Panel|Orders|Fit|All three since fit|All six since fit|Returned|"
                            "Failed at fit|Dropped from final pair", robust),
        "curves": table("Seed|Panel|Orders|Step|N|Exact|Key|Order|Three|Six|Kept three|"
                        "Kept six|Lost six|New six", curves),
        "paths": table("Seed|Step|Orders|Row 1|Row 2|Both|Exact there|Trace 1|Trace 2|Stop|Exact", paths),
        "edits": table("Seed|Step|Orders|Margin|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips", edits),
        "earlier": table("Seed|Step|Value|Selection|Value loop|BA|Key loop|BA", skills),
        "controls": table("Seed|Step|Orders|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|Gate", controls),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", type=int, choices=MILESTONES)
    end = parser.parse_args().end
    saved = {s: json.loads((ROOT/f"lag-groups-{s}-{end}.json").read_bytes()) for s in SEEDS}
    for key, body in summarize(histories(end), saved, end).items():
        print(key, body, sep="\n")
