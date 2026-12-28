"""Do gains in two native row rankings also reach answers and paired edits?"""

import argparse
import csv
from io import StringIO
from pathlib import Path

from sss.suites.ascii_school.reader_ba_long import BLOCKS, SEEDS
from .reader_ba_diagnostic import anchors, require, rows
from .reader_ba_long import audit_block, load
from .reader_substeps_control_pairs import EDITS
from .reader_substeps_lag_panels import overlap


def partition(n, located, exact, joint, strict, pairs):
    """The rankings concern only the original. Both correct pairs include that original."""
    require(all(type(x) is int for x in (n, located, exact, joint)) and n > 0
            and 0 <= joint <= min(located, exact) and located+exact-joint <= n, "Invalid joint count")
    low, high = overlap(n, exact, strict, pairs)
    return dict(located=located, joint=joint, located_wrong=located-joint,
                exact_elsewhere=exact-joint, exact=exact, key=pairs["key"], reorder=pairs["order"],
                three_min=low, three_max=high, joint_three_min=max(0, joint+low-exact),
                joint_three_max=min(joint, high), strict=strict)


def contrasts(records, step):
    cells = {}
    for r in records:
        if r["step"] != step:
            continue
        key = (r["seed"], r["architecture"], r["split"], r["program"], r["signal"])
        require(key not in cells, "Duplicate reading")
        cells[key] = r
    require(len(cells) == 96, "All 24 readers and four panels required")
    for seed in SEEDS:
        for arch in ("packet", "sequence"):
            for panel in ("practice", "validation"):
                for program in ("familiar", "omitted"):
                    group = (seed, arch, panel, program)
                    values = {}
                    for signal in ("both", "shift", "trace", "answer"):
                        require((*group, signal) in cells, "Missing arm")
                        r = cells[(*group, signal)]
                        require(r["software_controls"] == "pass" and r["solver_strict"] == r["n"],
                                "Check controls before interpretation")
                        values[signal] = partition(r["n"], r["native_both"], r["exact"],
                                                   r["native_exact_both"], r["strict"],
                                                   {k: r[k+"_both"] for k in EDITS})
                    a = values["both"]
                    for control in ("shift", "trace", "answer"):
                        b = values[control]
                        out = dict(step=step, seed=seed, architecture=arch, split=panel, program=program,
                                   control=control, n=r["n"], one_step_90=r["one_step_90"])
                        for name, data in (("both", a), ("control", b)):
                            out.update({name+"_"+k: v for k, v in data.items()})
                        for k in ("located", "joint", "located_wrong", "exact_elsewhere",
                                  "exact", "key", "reorder", "strict"):
                            out["delta_"+k] = a[k]-b[k]
                        for k in ("three", "joint_three"):
                            out["delta_"+k+"_min"] = a[k+"_min"]-b[k+"_max"]
                            out["delta_"+k+"_max"] = a[k+"_max"]-b[k+"_min"]
                        yield out


def report(paths):
    require(len(paths) in (3, 4), "Supply the full continuation chain through 36864 or 49152")
    runs, retained = anchors()
    for start, path in zip(BLOCKS, paths):
        current = load(path)
        require(len(current) == 24, "Partial cohort")
        audit_block(runs, current, start)
        runs = current
    step = runs[0]["rows"][-1]["step"]
    output = StringIO()
    data = list(contrasts(rows(runs, retained), step))
    writer = csv.DictWriter(output, fieldnames=list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blocks", type=Path, nargs="+")
    args = parser.parse_args()
    print(report(args.blocks), end="")


if __name__ == "__main__":
    main()
