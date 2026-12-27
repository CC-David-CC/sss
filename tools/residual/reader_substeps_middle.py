"""Three native readings before the locked SUBSTEPS endpoint."""

import argparse

from sss.suites.ascii_school.reader_substeps import panels
from .reader_ba_views import census
from .reader_substeps_control_pairs import NEGATIVES
from .reader_substeps_curricula import ARCHES, CONTROLS, SEEDS, cohort, compare, require, table
from .reader_substeps_field_switch import symbols
from .reader_substeps_program import reordered
from .reader_substeps_selection import partition
from .reader_substeps_stalls import triggers
from .reader_substeps_trajectories import practice_gap, retained


def sustained(middle, left, right):
    """Sharp bounds on successes at readings 2 and 3 that failed at reading 1.

    Within the successes at reading 2, left also passed reading 1 and
    right also passed reading 3. Their identities are unavailable.
    """
    require(0 <= left <= middle and 0 <= right <= middle, "Impossible overlap")
    return max(0, right-left), min(right, middle-left)


def stall_windows(points, schedule):
    require(len(points) == 3 and schedule in CONTROLS, "Wrong observations")
    if schedule != "direct":
        return ("—",)*4
    return (*triggers(points[:2]), *triggers(points[1:]))


def permutation_audit(pairs):
    """Five views permute all originals. Recover the sixth across both families."""
    out = []
    for panel, requests in panels().items():
        size = census(requests)
        for seed in SEEDS:
            for name, runs in pairs:
                row = runs[seed][-1]["rows"][-1]
                cells = row["scores"][panel]["native"]["cells"]
                f, b = (cells[k]["stages"][-1] for k in ("familiar", "omitted"))
                counts = reordered(f, b, size)
                lost = [q["exact"]-q["edits"]["order"]["both"] for q in (f, b)]
                require(counts[3] == sum(lost), "Wrong family breakdown")
                out.append((seed, panel, name, 4*size, *counts, *lost))
    return table("Seed|Panel|Schedule|N|Original|Reordered|Both|Lost|Gained|Lost familiar|Lost BA", out)


def only_key_bounds(failed, key_only, flipped):
    """Bound a subset of failed pairs using its overlap with key-only successes."""
    require(all(type(n) is int for n in (failed, key_only, flipped))
            and 0 <= key_only <= failed and 0 <= flipped <= failed, "Wrong failed-pair counts")
    return max(0, key_only+flipped-failed), min(key_only, flipped)


def prompt_changes(panel, n):
    """Changing prompts 29 to 30 can preserve the answer or require a new symbol."""
    both, _, key, _ = partition(panel, n, False)
    failed = n-both
    for name in ("conflict", "coincide"):
        cell = panel["selection"][name]
        size, flips, correct = (cell[k] for k in ("n", "changed", "both"))
        # Both stopped answers must flip on conflicts and agree on ties.
        wrong_flips = flips-correct if name == "conflict" else flips
        require(0 <= correct <= size and 0 <= wrong_flips <= size-correct, "Impossible prompt flips")
        lo, hi = only_key_bounds(failed, key, wrong_flips)
        yield name, size, flips, correct, wrong_flips, lo, hi, cell["membership"]["strict"]


def prompt_table(runs):
    rows = []
    for seed in SEEDS:
        for block in runs[seed][-2:]:
            row = block["rows"][-1]
            for panel, n in (("practice", 1536), ("validation", 1152), ("fresh", 1152)):
                rows.extend((seed, row["step"], panel, *part) for part in prompt_changes(row["scores"][panel], n))
    return table("Seed|Step|Panel|Targets|N|Flips|Both|Failed flips|Key only min|Max|Strict", rows)


def report(arch, schedule):
    end = 36864
    runs = cohort(arch, schedule, end)
    staged = cohort(arch, "staged", end)
    tables = compare(staged, runs, arch, schedule, end, "total")
    tables["order"] = permutation_audit((("staged", staged), (schedule, runs)))
    progress, flags, checks, rates = [], [], [], []
    for seed in SEEDS:
        scores = [b["rows"][-1]["scores"] for b in runs[seed]]
        points = [tuple(s[p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                        for p in ("practice", "fresh")) for s in scores]
        # Interleaved checkpoints span 6,144 composition updates. The
        # stall rule requires a full 12,288 between native readings.
        flags.append((seed, *points[0], *points[1], *points[2], *stall_windows(points, schedule),
                      *(retained(scores[-1], k) for k in ("familiar", "omitted"))))
        for panel in ("validation", "fresh"):
            for family in ("familiar", "omitted"):
                cells = [s[panel]["native"]["cells"][family] for s in scores]
                first, middle, last = (c["membership"]["strict"] for c in cells)
                left, right = (c["change"]["retained"] for c in cells[1:])
                require(left <= first and right <= last, "Excess retention")
                lo, hi = sustained(middle, left, right)
                progress.append((seed, panel, family, first, middle, last, left, right,
                                 middle-right, last-right, lo, hi))
                if panel == "fresh":
                    cell = cells[-1]
                    count = symbols(cell["stages"][-1], cell["membership"]["n"])
                    checks.append((seed, family, count, *(cell["controls"][k]["strict"]
                                                        for k in ("solver", *NEGATIVES))))
                    elapsed = sum(b["elapsed"] for b in runs[seed])
                    charged = elapsed + sum(b["archive"]["seconds"] for b in runs[seed])
                    rates.append((seed, family, f"{elapsed:.2f}", f"{charged:.2f}",
                                  f"{right/elapsed:.5f}", f"{lo/charged:.5f}", f"{hi/charged:.5f}"))
    tables["checks"] = table(
        "Seed|Family|Symbol|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse", checks)
    tables["rates"] = table(
        "Seed|Family|Runner s|Charged s|Kept/s|Sustained min/s|Max/s", rates)
    tables["retention"] = table(
        "Seed|Panel|Family|First|Middle|Final|Kept 1–2|Kept 2–3|Lost|New|Sustained min|Max", progress)
    tables["flags"] = table(
        "Seed|Practice 1|Fresh 1|Practice 2|Fresh 2|Practice 3|Fresh 3|Stall 1–2|Acquired 1–2|"
        "Stall 2–3|Acquired 2–3|Familiar gate|BA gate", flags)
    tables["fit"] = practice_gap(runs)
    if schedule == "interleaved":
        tables["prompts"] = prompt_table(runs)
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("arch", choices=ARCHES)
    parser.add_argument("schedule", choices=CONTROLS)
    args = parser.parse_args()
    print("\n\n".join(report(args.arch, args.schedule).values()))
