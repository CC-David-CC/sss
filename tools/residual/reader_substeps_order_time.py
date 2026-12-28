"""Replay the two complete practice-order follow-ups and charge each new run once."""

import argparse
import json
from pathlib import Path

from sss.suites.ascii_school.reader_substeps_order_retention import BASE, STEP, blocks
from .reader_substeps import require
from .reader_substeps_field_summary import table
from .reader_substeps_order_cost import capture, cost
from .reader_substeps_order_pairs import WIDTHS
from .reader_substeps_order_replay import comparisons, histories
from .reader_substeps_order_turnover import write


def measured(records):
    expected = blocks()[:len(records)]
    require(len(records) in (12, 24) and [c["block"] for c in records] == [list(b) for b in expected]
            and len({c["checkpoint"] for c in records}) == len(records), "Incomplete clock cohort")
    return expected


def turnover(current, previous, train, wall):
    """Turnover rates are counts per second, including losses as positive counts."""
    n = current["membership"]["n"]
    kept = current["change"]["retained"]
    gained, lost = (current["change"][k] for k in ("gained", "lost"))
    require(previous["membership"]["n"] == n and 0 < train <= wall
            and all(type(v) is int and v >= 0 for v in (kept, gained, lost))
            and kept+gained+lost <= n and kept+gained == current["membership"]["strict"]
            and kept+lost == previous["membership"]["strict"], "Invalid fresh turnover")
    counts = kept, gained, lost
    return (*counts, *(f"{n/t:.5f}" for t in (train, wall) for n in counts))


def costs(runs, records, proof=None):
    rows, rates, survival = [], [], []
    times = {}
    for block, clock in zip(measured(records), records, strict=True):
        key, step = block[:3], block[-1]
        j = 1+(step-BASE)//STEP
        chain = runs[key]
        require(len(chain) == 2+len(records)//12, "Different endpoint")
        run = chain[j]
        rows.append(cost(run, clock, continuation=True))
        train, wall = run["rows"][-1]["train_s"], clock["wall_ns"]/1e9
        times.setdefault(key, []).append((train, wall))
        old, new = [b["rows"][-1]["scores"]["fresh"]["native"]["cells"] for b in chain[j-1:j+1]]
        for family in WIDTHS:
            rates.append((*block, family, *turnover(new[family], old[family], train, wall)))
    result = dict(
        times=table("Init|Stream|Phase|End|Train|Assess|Pair|Setup and checks|Save|Relay|Run|Wall|Examples/s", rows),
        rates=table("Init|Stream|Phase|End|Orders|Kept|Gain|Loss|Keep/train s|Gain/train s|Loss/train s|"
                    "Keep/wall s|Gain/wall s|Loss/wall s", rates))
    if proof is not None:
        require(len(records) == 24, "Survival needs both continuations")
        checked = comparisons(runs, proof)
        for key, saved in times.items():
            train, wall = map(sum, zip(*saved, strict=True))
            # The newly trained phase-zero histories occur as the common base of two contrasts.
            init, stream, phase = key
            target = (init, stream, phase or 1)
            for family in WIDTHS:
                pair = checked[target, "fresh", family]
                kept = pair["shifted" if phase else "base"]["both"]
                survival.append((*key, family, kept, f"{train:.3f}", f"{wall:.3f}",
                                 f"{kept/train:.5f}", f"{kept/wall:.5f}"))
        result["survival"] = table("Init|Stream|Phase|Orders|Kept|Train s|Wall s|Keep/train s|Keep/wall s", survival)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clocks", type=Path)
    parser.add_argument("--logs", type=Path, nargs="+")
    parser.add_argument("--survival", type=Path)
    args = parser.parse_args()
    if args.logs:
        clocks = [capture(p.read_text(), b, continuation=True)
                  for p, b in zip(args.logs, blocks()[:len(args.logs)], strict=True)]
    else:
        clocks = json.loads(args.clocks.read_bytes())
    end = measured(clocks)[-1][-1]
    result = costs(histories(end), clocks, json.loads(args.survival.read_bytes()) if args.survival else None)
    if args.logs:
        write(args.clocks, clocks)
    for title, data in result.items():
        print(title, data, sep="\n")
