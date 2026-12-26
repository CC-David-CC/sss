"""Verify private move continuations and export only group and item totals."""

import argparse
import csv
import sys
from itertools import product
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.move_dialogue import LONG, PIVOT, STEPS, source, stream, weight
from .dialogue_audit import ARCH, ROOT, MEASURES, change, check, controls, lines

SEEDS = (7310, 7311, 7312)
ARMS = ("early", "always", "never")
FIELDS = ("seed", "model", "arm", "step", "fit", "fit_joint", "answer", "why", "joint",
          "reason_items", "kept_from_640", "kept_since_last", "joint_since_last",
          "blank_answer", "blank_joint", "permuted_answer", "permuted_joint")
PATH = ROOT/"extension.csv"


def collect(root):
    panels = source()[2]
    folder = root/"out"
    vocab = file_sha256(root/"corpus/lex.json")
    result = []
    for seed, model in product(SEEDS, ARCH):
        prefix = "move" if seed == 7310 else f"seed-{seed}"
        suffix = "" if seed == 7310 else f"-{seed}"
        name = "pilot" if seed == 7310 else prefix
        parent = file_sha256(folder/f"{name}-{model}/dialogue-1024.pt")
        order = digest(stream(seed, 1152))
        common = {}
        for arm in ARMS:
            short = folder/f"{prefix}-{model}-{arm}"
            long = folder/f"depth{suffix}-{model}-{arm}"
            h, *rows = lines(short/"metrics.jsonl")
            hdr, replay, *extra = lines(long/"metrics.jsonl")
            expect = dict(seed=seed, model=model, arm=arm, parent=parent, panels=panels,
                          limits=[4096, 1024], parameters=30482944, budget="pilot",
                          lexicon=vocab, order=order, schedule=list(STEPS))
            check(all(h[k] == v for k, v in expect.items()), "Wrong language parent or design")
            check(hdr == dict(h, schedule=list(LONG), prior_sha=file_sha256(short/"metrics.jsonl")),
                  "Wrong continuation")
            check([r["step"] for r in rows] == list(STEPS) and replay["step"] == 1152 and
                  [r["step"] for r in rows+extra] == list(LONG), "Missing reading")
            for key in (*MEASURES, "fit", "fit_joint", "flips", "controls"):
                check(replay[key] == rows[-1][key], "Discontinuity at 1152")
            for path, sample in ((short, rows[-1]), (long, extra[-1])):
                check(file_sha256(path/f"step-{sample['step']}.pt") == sample["checkpoint"],
                      "Checkpoint mismatch")
            pivot = rows[STEPS.index(PIVOT)]["answer"]["flags"]
            previous = None
            for row in rows+extra:
                step = row["step"]
                check(row["explanation_weight"] == (weight(arm, step) if step else 0), "Wrong weight")
                if step <= 128 or (arm != "never" and step <= PIVOT):
                    scores = [row[k] for k in (*MEASURES, "fit", "fit_joint", "losses")]
                    check(scores == common.setdefault(step, scores), "Unmatched prefix")
                for key in MEASURES:
                    mask = row[key]["flags"]
                    check(len(mask) == 48 and set(mask) <= {0, 1}
                          and sum(mask) == row[key]["groups"], "Bad scores")
                a, w, j = (row[k]["flags"] for k in MEASURES)
                check(j == [x*y for x, y in zip(a, w)], "Not a joint success")
                result.append([seed, model, arm, step, row["fit"], row["fit_joint"],
                               sum(a), sum(w), sum(j), row["why"]["items"],
                               change(pivot, a)["kept"] if step >= PIVOT else None,
                               change(previous["answer"]["flags"], a)["kept"] if previous else None,
                               change(previous["joint"]["flags"], j)["kept"] if previous else None,
                               *[v for k in ("no_facts", "permuted")
                                 for v in row.get("controls", {}).get(k, [None, None])]])
                previous = row
    verify(result)
    return result


def verify(rows):
    check(controls() == [48, 0, 48, 0], "Generator controls")
    expected = list(product(SEEDS, ARCH, ARMS, LONG))
    check([tuple(r[:4]) for r in rows] == expected, "Incomplete grid")
    table = {}
    for row in rows:
        seed, model, arm, t, fit, both, a, w, j, reasons, base, keep, joint, *ctrl = row
        check(0 <= both <= fit <= 768 and 0 <= a <= 48 and 0 <= w <= 48 and
              max(0, a+w-48) <= j <= min(a, w) and 8*w <= reasons <= 384, "Bad counts")
        check(ctrl == ([0]*4 if t == PIVOT or t >= 1152 else [None]*4), "Control changed")
        results = table.setdefault((seed, model, arm), {})
        if t:
            old = results[LONG[LONG.index(t)-1]]
            for x, y, z in ((a, old["answer"], keep), (j, old["joint"], joint)):
                check(max(0, x+y-48) <= z <= min(x, y), "Impossible overlap")
        else:
            check(keep is joint is None, "No prior reading")
        results[t] = dict(zip(FIELDS, row, strict=True))
        if t >= PIVOT:
            n = results[PIVOT]["answer"]
            check(max(0, n+a-48) <= base <= min(n, a) and (t != PIVOT or base == a), "Pivot")
        else:
            check(base is None, "Early pivot")
        if t <= 128 or (arm != "never" and t <= PIVOT):
            check(list(results[t].values())[4:] ==
                  list(table[seed, model, "early"][t].values())[4:], "Prefix drift")
    return table


def read():
    with PATH.open(newline="") as handle:
        reader = csv.reader(handle)
        check(tuple(next(reader)) == FIELDS, "Header")
        return verify([[v if i in (1, 2) else int(v) if v else None for i, v in enumerate(row)]
                       for row in reader])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    if args.source:
        totals = collect(args.source)
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(totals)
    else:
        print(len(read()), "verified trajectories")
