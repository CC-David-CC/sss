"""Measure the cost and edit sensitivity of the isolated field readers."""

import argparse

from .reader_substeps_long import SEEDS, load, report, require, table


def rate(runs, split):
    """Count only new conflict groups at the final two measured boundaries."""
    require(len(runs) >= 2, "No pair of field readings")
    start = runs[0]["boundary"][split]["selection"]["conflict"]["membership"]
    require(start["strict"] == 0, "Initial successes require an independent overlap")
    final = runs[-1]["rows"][0]["scores"][split]["selection"]["conflict"]
    retained = final["change"]["retained"]
    require(0 <= retained <= final["membership"]["strict"] <= start["n"], "Invalid retained count")
    train = sum(r["rows"][0]["train_s"] for r in runs)
    elapsed = sum(r["elapsed"] for r in runs)
    archive = sum(r["archive"]["seconds"] for r in runs)
    require(0 < train < elapsed and archive > 0, "Invalid costs")
    return retained, train, elapsed, archive, retained/(elapsed+archive)


def details(blocks):
    main = report(blocks)
    costs, controls, edits, failures, transitions = [], [], [], [], []
    for seed in SEEDS:
        runs = blocks[seed]
        n, train, elapsed, archive, speed = rate(runs, "fresh")
        costs.append((seed, n, f"{train:.2f}", f"{elapsed:.2f}", archive, f"{speed:.5f}"))
        for r in runs:
            row, = r["rows"]
            fresh = row["scores"]["fresh"]
            step = row["step"]
            for prompt in ("26", "29", "30"):
                v = fresh["fields"][prompt]
                last = v["stages"][-1]
                parts, loc = last["parts"], v["block4"]
                failures.append((seed, step, prompt, loc["right"], loc["right_exact"], loc["missed_exact"],
                                 parts["symbol_only"], parts["stop_only"], parts["neither"],
                                 last["helper"][0], f'{last["margin"]:.2f}'))
                edits.append((seed, step, prompt, *(x for name in ("key", "first", "order", "alternative")
                             for x in (last["edits"][name]["both"], parts["pairs"][name]["symbol_flips"]))))
                delta = v["change"]
                transitions.append((seed, step, prompt, row["scores"]["practice"]["fields"][prompt]["stages"][-1]["exact"],
                                    v["membership"]["strict"], delta["retained"], delta["lost"], delta["gained"]))
                for split in ("validation", "fresh"):
                    cell = row["scores"][split]["fields"][prompt]
                    tests = cell["controls"]
                    common = cell["stages"][-1]["common"]
                    controls.append((seed, step, split, prompt, common["distinct"], common["most_common"],
                                     *(tests[k]["strict"] for k in ("solver", "identity", "constant", "blind", "shifted"))))
    return dict(**main,
                costs=table("Seed|New kept|Training|Elapsed|Archive|Kept/s", costs),
                transitions=table("Seed|Step|Prompt|Practice exact|Fresh strict|Kept|Lost|New", transitions),
                failures=table("Seed|Step|Prompt|Row|Exact there|Exact elsewhere|Symbol only|Stop only|Neither|Trace|Margin", failures),
                edits=table("Seed|Step|Prompt|Key pair|Flips|Op pair|Flips|Order pair|Flips|Alt pair|Flips", edits),
                controls=table("Seed|Step|Panel|Prompt|Distinct|Mode|Solver|Identity|Constant|Blind|Shift", controls))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int)
    print("\n\n".join(details(load(parser.parse_args().end)).values()))
