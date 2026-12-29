"""Check practice fit, solver margins and paired edits from verified SUSTAIN aggregates."""

import argparse
import json
import sys

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_signal import FAMILIAR
from sss.suites.ascii_school.reader_sustain import ARMS, OFFSETS, SEEDS, SPLITS
from .reader_key_verify import EDITS, PROGRAMS, counts, fields
from .reader_prevention_pairs import breakdown
from .reader_substeps_lag_loss import csv_bytes
from .reader_sustain import ROOT, N, verify
from .reader_switch_pairs import CHANGED

SHORTCUTS = ("constant", "identity", "first", "last", "reversed", "fixed")


def comparison(baseline, native, path):
    """Fixed controls predict final answers. A path additionally requires a valid handoff."""
    fields(baseline, ("solver", *SHORTCUTS))
    counts(baseline, baseline, N)
    require(baseline["solver"] == N, "Failed solver")
    require(all(type(v) is int and 0 <= v <= N for v in (native, path)), "Invalid score")
    best = max(baseline[k] for k in SHORTCUTS)
    return dict(**baseline, strongest=best, native_margin=native-best, path_margin=path-best)


def response(r):
    """Partition stopped answers. Bounds avoid assuming correctness from row ranks."""
    symbol, stop, exact, joint = (r[k] for k in ("symbol", "stop", "exact", "joint"))
    classes = dict(exact=exact, symbol_only=symbol-exact, stop_only=stop-exact,
                   neither=N-symbol-stop+exact)
    counts(classes, classes, N)
    counts(r, ("joint", "first_row", "second_row", "trace_first", "trace_second"), N)
    require(r["first_row"]+r["second_row"]-N <= joint <= min(r["first_row"], r["second_row"]),
            "Incompatible row ranks")
    return dict(**classes, first_row=r["first_row"], second_row=r["second_row"], joint=joint,
                trace_first=r["trace_first"], trace_second=r["trace_second"],
                rows_right_answer_wrong_min=max(0, joint-exact),
                rows_right_answer_wrong_max=min(joint, N-exact))


def edit_counts(name, item):
    """Expected response behavior alone can include two wrong answers."""
    require(name in EDITS, "Unknown edit")
    counts(item, ("both", "flips"), N)
    expected = item["flips"] if name in CHANGED else N-item["flips"]
    require(item["both"] <= expected, "Contradictory native edit")
    return dict(native_both=item["both"], native_flips=item["flips"],
                native_behavior_only=expected-item["both"], native_opposite=N-expected)


def tables(reports):
    """Input is one complete verified comparison per seed. Never pool repeated readings."""
    fields(reports, SEEDS)
    scores, edits = [], []
    for seed in SEEDS:
        report = reports[seed]
        require(report["seed"] == seed, "Wrong reader")
        fields(report["arms"], ARMS)
        for arm in ARMS:
            for t, point in zip(OFFSETS, report["arms"][arm]["rows"], strict=True):
                require(point["offset"] == t, "Wrong offset")
                fields(point["fit"], FAMILIAR)
                counts(point["fit"], FAMILIAR, N)
                for p in SPLITS:
                    programs = point["scores"][p]["programs"]
                    key = dict(seed=seed, arm=arm, offset=t, panel=p)
                    for program in PROGRAMS:
                        r = point["native"][p][program]
                        calls = programs[program]["arms"]
                        free = calls["self_full"]
                        controls = report["controls"][p][program]["strict"]
                        margins = comparison(controls, r["strict"], free["path_strict"])
                        scores.append(dict(**key, program=program, n=N, practice=point["fit"].get(program),
                                           **response(r), strict=r["strict"], first=free["first"],
                                           accepted=free["valid"], path=free["both"],
                                           path_strict=free["path_strict"], final_only=free["final_only"],
                                           restricted=calls["self_keys"]["both"], supplied=calls["true"]["both"],
                                           **{"control_"+k: v for k, v in margins.items()}))
                        for pair in breakdown(programs, program):
                            native = edit_counts(pair["edit"], r["edits"][pair["edit"]])
                            edits.append(dict(**key, **pair, **native))
    require(len(scores) == 1152 and len(edits) == 5760, "Incomplete controls")
    return dict(scores=scores, edits=edits)


def study(root=ROOT):
    reports = {s: verify(json.loads((root/f"sustain-{s}.json").read_bytes()), root=root) for s in SEEDS}
    return tables(reports)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", choices=("scores", "edits"))
    args = parser.parse_args()
    sys.stdout.buffer.write(csv_bytes(study()[args.table]))
