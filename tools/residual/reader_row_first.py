"""Check the first B read under a change of second instruction in the layout study."""

import argparse
import sys

from sss.suites.ascii_school.reader_substeps import panels
from .reader_ba_first import aligned, measure
from .reader_ba_instructions import separate
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_row_report import ARMS, ENDS, MILESTONES, SEEDS, SIZES, analyze, blocks, require


def intersection(n, *ranges):
    """Bounds on simultaneous events without matching private memberships."""
    require(type(n) is int and n > 0 and ranges and
            all(type(a) is int and type(b) is int and 0 <= a <= b <= n for a, b in ranges),
            "Invalid event size")
    return max(0, sum(a for a, _ in ranges)-(len(ranges)-1)*n), min(b for _, b in ranges)


def comparison(scores, split, n):
    """Compare BB to BA on the same table and key. Always use the final answer pair."""
    samples = list(measure({"scores": {split: scores[split]["native"]}}, split, n))
    final = samples[-1]
    hits = final["answer_both"]
    for native, trace in zip(samples[::2], samples[1::2], strict=True):
        require((native["source"], trace["source"]) == ("native", "helper")
                and native["layer"] == trace["layer"] and final["layer"] == 8, "Mismatched layers")
        result = dict(n=n, layer=native["layer"], answer_both=hits, answer_flips=final["answer_flips"])
        for name, item in (("native", native), ("trace", trace)):
            for k in ("familiar", "ba"):
                result[name+"_"+k] = item[k]
            for k in ("bb", "both", "bb_only", "ba_only"):
                result[name+"_"+k+"_min"], result[name+"_"+k+"_max"] = item[k]
        index = native["layer"]//2-1
        cells = scores[split]["native"]["cells"]
        f, b = (cells[k]["stages"][index] for k in ("familiar", "omitted"))
        result.update(familiar_mass=f["mass"][0], ba_mass=b["mass"][0])
        within, crossing = separate(f, b, n, "second")
        for name, pair in (("aa_ab", within), ("bb_ba", crossing)):
            result.update({name+"_"+k: pair[k] for k in ("both", "flips", "state", "logits", "shift")})
        # Native chose the right first row on BB only, trace got it on both prompts.
        events = (native["bb_only"], trace["both"])
        result["divergence_min"], result["divergence_max"] = intersection(n, *events)
        result["divergence_miss_min"], result["divergence_miss_max"] = intersection(
            n, *events, (n-hits, n-hits))
        yield result


def readings(grid, end):
    analyze(grid, end)
    sizes = {k: aligned(pairs) for k, pairs in panels().items()}
    require(sizes == {k: v//2 for k, v in SIZES.items()}, "Wrong panel")
    for seed in SEEDS:
        for step in ENDS:
            if step > end:
                break
            for arm in ARMS:
                row = grid[seed, arm, step]["rows"][-1]
                for panel, n in sizes.items():
                    for result in comparison(row["scores"], panel, n):
                        yield dict(seed=seed, step=step, arm=arm, panel=panel, **result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", choices=MILESTONES, type=int)
    end = parser.parse_args().end
    sys.stdout.buffer.write(csv_bytes(list(readings(blocks(end), end))))


if __name__ == "__main__":
    main()
