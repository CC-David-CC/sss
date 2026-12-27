"""How many response changes and invariances can survive two wrong answers?"""

import argparse

from .reader_ba_views import within
from .reader_substeps_field_switch import FORKS, SEEDS, STRIDE, load, require, table
from .reader_substeps_program import bounds, retained, span


def errors(n, exact, key_both, key_flips, order_both, order_flips):
    """The changed key permutes each table/program. Reordering preserves the target."""
    require(all(type(v) is int for v in (n, exact, key_both, key_flips, order_both, order_flips))
            and 0 <= exact <= n and max(0, 2*exact-n) <= key_both <= min(key_flips, exact)
            and key_flips <= n and 0 <= order_both <= exact
            and exact-order_both <= order_flips <= n-order_both, "Inconsistent edit counts")
    # Each side of the key pairs is correct exactly 'exact' times, including stop.
    one = 2*(exact-key_both)
    neither = n-key_both-one
    uncredited = key_flips-key_both
    wrong_changes = max(0, uncredited-one), min(neither, uncredited)
    return wrong_changes, n-order_flips-order_both


def report(runs, end):
    require(type(end) is int and 2*STRIDE <= end <= FORKS[1]-FORKS[0] and end % STRIDE == 0,
            "Need matching adjacent readings")
    tables = {}
    for panel, width in (("practice", 768), ("validation", 576), ("fresh", 576)):
        rows = []
        for seed in SEEDS:
            for family, n in (("familiar", 3*width), ("omitted", width)):
                for fork in FORKS:
                    prev, curr = runs[fork][seed][-2:]
                    cells = []
                    for step, block in ((end-STRIDE, prev), (end, curr)):
                        cfg, row = block["design"], block["rows"][0]
                        require((cfg["fork"], cfg["seed"], row["step"]) == (fork, seed, fork+step),
                                "Wrong order or horizon")
                        cells.append(row["scores"][panel]["native"]["cells"][family])
                    before, now = cells
                    exact, key, flips, order, changed, six = within(now["stages"][-1], n)
                    wrong, unchanged = errors(n, exact, key, flips, order, changed)
                    joint, located = bounds(now)
                    kept = retained(n, bounds(before)[0], joint, before["stages"][-1]["strict"],
                                    six, now["change"]["retained"])
                    rows.append((seed, family, fork, exact, flips, key, span(wrong), n-changed, order,
                                 unchanged, span(joint), span(located), span(kept)))
        tables[panel] = table("Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|"
                              "Order same|Both right|Same wrong|Three|Located|Kept three", rows)
    return tables


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("composition", type=int, choices=range(2*STRIDE, FORKS[1]-FORKS[0]+1, STRIDE))
    end = p.parse_args().composition
    for section in report({f: load(f, f+end) for f in FORKS}, end).values():
        print(section, end="\n\n")
