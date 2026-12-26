"""What the pinned BA summaries alone identify about the two generated tokens."""

import csv
import sys

from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, views
from .audit_structured_replication import require
from .reader_ba_diagnostic import UNKNOWN, anchors, original
from .reader_ba_instructions import EDITS, aligned
from .reader_ba_long import audit_block, controls_pass

FIRST = "d0a56ab3aae9fbfc400a4fe686eefd8d6117c4cc01ebd8c183c7bf413744f66d"
SECOND = "db52a28432927f802e1ad4deb275ea6f1c3d0a7841b9a0c4dd3a510605f077cd"


def snapshot():
    root, _ = anchors()
    first = original([f"ba12288-{s}.jsonl" for s in ("6", "rotation4", "rotation6", "rotation8")], FIRST)
    second = original([f"ba24576-rotation{i}.jsonl" for i in (2, 4, 6)], SECOND)
    require(len(first) == 24 and len(second) == 18, "Different endpoint set")
    audit_block(root, first, 2304)
    audit_block(first, second, 12288)
    for runs in (first, second):
        require(all(map(controls_pass, runs)), "Software control failed")
        for i in range(0, len(runs), 6):
            for a, b in zip(runs[i:i+3], runs[i+3:i+6], strict=True):
                left, right = a["design"], b["design"]
                require(left["cell"].replace("packet_", "sequence_") == right["cell"]
                        and all(left[k] == right[k] for k in ("seed", "initial", "practice", "tables",
                                                            "order", "steps")), "Unmatched exposure")
    return {12288: first, 24576: second}


def endpoint(cohort, seed, cell, step):
    rows = [r for r in cohort.get(step, ()) if (r["design"]["seed"], r["design"]["cell"]) == (seed, cell)]
    require(len(rows) == 1 and rows[0]["rows"][-1]["step"] == step, "Outside registered snapshot")
    return rows[0]


def partition(stage):
    n, stop, exact = stage["common"]["families"], stage["stop"], stage["exact"]
    require(0 <= exact <= stop <= n, "Impossible stop intersection")
    unresolved = UNKNOWN if n != stop else 0
    return dict(n=n, both=exact, stop_only=stop-exact, symbol_only=unresolved, neither=unresolved,
                symbol_min=exact, symbol_max=exact+n-stop)


def limits(familiar, omitted, name):
    """Count changes where both stops are known. Reordered rows are separate calls."""
    f, b = map(partition, (familiar, omitted))
    require(name in ("familiar", "omitted") and f["n"] == 3*b["n"], "Wrong original populations")
    stage = familiar if name == "familiar" else omitted
    out = partition(stage)
    n = out["n"]
    # Key changes permute originals inside each program. Instruction edits
    # permute the full bank. When all familiar originals stop, every missing
    # BA stop appears in exactly one pair in each direction for each edit.
    for edit in ("key", *EDITS, "order"):
        missing = None
        if edit == "key" and stage["stop"] == n:
            missing = 0
        if edit in EDITS and familiar["stop"] == f["n"]:
            missing = b["n"]-omitted["stop"]
        flips = stage["edits"][edit]["flips"]
        require(0 <= flips <= n and (missing is None or missing <= flips), "Impossible flip count")
        out[edit+"_both_stops"] = UNKNOWN if missing is None else n-missing
        out[edit+"_flips_both_stops"] = UNKNOWN if missing is None else flips-missing
        out[edit+"_symbol_flips"] = flips if missing == 0 or flips == 0 else UNKNOWN
    return out


def summaries(cohort):
    for pairs in tables().values():
        aligned(pairs)
        for pair in pairs:
            for ops in PROGRAMS:
                groups = [views(pair, k, ops) for k in KEYS]
                require({g["key"] for g in groups} == {g["original"] for g in groups}, "Changed key bank")
    for step, runs in cohort.items():
        for run in runs:
            d = run["design"]
            for split, panel in run["rows"][-1]["scores"].items():
                a, b = (panel["cells"][s] for s in ("familiar", "omitted"))
                pairs = [(str(i*2), x, y) for i, (x, y) in
                         enumerate(zip(a["stages"], b["stages"], strict=True), 1)]
                pairs.extend((k, x, b["controls"][k]) for k, x in a["controls"].items())
                for layer, x, y in pairs:
                    for group in ("familiar", "omitted"):
                        yield dict(step=step, seed=d["seed"], cell=d["cell"], split=split, group=group,
                                   layer=layer, **limits(x, y, group))


def main():
    rows = list(summaries(snapshot()))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
