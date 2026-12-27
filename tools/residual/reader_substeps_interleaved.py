"""Trace value acquisition while all three tasks are trained from the start."""

import argparse
from collections import Counter

from sss.suites.ascii_school.reader_substeps import FIELDS, SIZES, batches
from .reader_substeps import require
from .reader_substeps_curricula import ARCHES, SEEDS, cohort, table


def prompts(seed):
    """Every F batch selects from the concatenated banks in prompt order."""
    plan = batches(seed, "interleaved", 12288)
    counts = Counter()
    for i, (task, ids) in enumerate(plan):
        require(task == "VFCC"[i % 4] and len(ids) == 8, "Wrong interleaving")
        if task == "F":
            counts.update(FIELDS[k//SIZES["V"]] for k in ids)
        else:
            counts[task] += len(ids)
    require(counts["V"] == 24576 and counts["C"] == 49152 and
            sum(counts[p] for p in FIELDS) == 24576, "Unmatched prompt budget")
    return counts


def report(arch):
    runs = cohort(arch, "interleaved", 12288)
    isolated = cohort(arch, "staged", 12288)
    exposure, rows, controls = [], [], []
    for seed in SEEDS:
        count = prompts(seed)
        exposure.append((seed, count["V"], *(count[p] for p in FIELDS), count["C"], count["V"]+count[26]))
        block, = runs[seed]
        old, = isolated[seed]
        for row, earlier in zip(block["rows"], old["rows"], strict=True):
            require(row["step"] == earlier["step"], "Unmatched comparison")
            cell = row["scores"]["fresh"]["fields"]["26"]
            read = cell["stages"][-1]
            staged = earlier["scores"]["fresh"]["fields"]["26"]["stages"][-1]
            parts = read["parts"]
            losses = [f'{row["interval"][t]["mean"][0]:.4f}' if row["step"] else "—" for t in "VFC"]
            rows.append((seed, row["step"], *losses, cell["block4"]["right"], parts["symbol"], read["stop"],
                         read["exact"], read["strict"], staged["exact"], staged["strict"]))
        for p in FIELDS:
            cell = block["rows"][-1]["scores"]["fresh"]["fields"][str(p)]
            q = cell["stages"][-1]
            control = cell["controls"]
            controls.append((seed, p, q["exact"], q["strict"], q["edits"]["key"]["both"],
                             q["edits"]["order"]["both"], q["common"]["distinct"],
                             q["common"]["most_common"],
                             *(control[k]["strict"] for k in ("solver", "constant", "blind", "shifted"))))
    return dict(
        exposure=table("Seed|V|F value|F destination|F key|C|All value", exposure),
        curves=table("Seed|Step|V loss|F loss|C loss|Row|Symbol|Stop|Exact|Strict|"
                     "Isolated exact|Isolated strict", rows),
        controls=table("Seed|Prompt|Exact|Strict|Key pair|Order pair|Distinct|Mode|Solver|Constant|Blind|Shift",
                       controls))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arch", choices=ARCHES)
    print("\n\n".join(report(p.parse_args().arch).values()))
