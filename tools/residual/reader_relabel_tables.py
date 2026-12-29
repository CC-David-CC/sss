"""Paired operation renaming comparisons. Inputs are aggregate readings from verified frozen endpoints."""

import argparse
import json
from collections import Counter
from functools import lru_cache
from itertools import product

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_substeps import panels
from .reader_relabel import COMPARED, CROSSED, METRICS, NAMES, POLICIES, reconcile, sizes
from .reader_relabel_controls import METHODS, study
from .reader_substeps_lag_loss import csv_bytes

STARTS = (24576, 49152)
SEEDS = (7612, 7613, 7614)
PANELS = ("fresh", "validation")
N = 576


def thresholds(rows, census):
    """The highest scoring negative control is specific to the program, panel and rewrite policy."""
    index = {}
    for row in rows:
        key = tuple(row[k] for k in ("panel", "program", "policy", "method"))
        pane, name, policy, method = key
        require(key not in index and pane in PANELS and name in NAMES and policy in POLICIES
                and method in METHODS, "Unexpected control cell")
        require(type(row["n"]) is int and row["n"] == N and row["different"] == census[pane][name]["different"]
                and all(type(row[k]) is int for k in ("original", "strict", "different"))
                and 0 <= row["strict"] <= row["original"] <= N, "Bad control count")
        require(method != "solver" or row["strict"] == N, "Solver failed")
        index[key] = row["strict"]
    require(len(index) == len(PANELS)*len(NAMES)*len(POLICIES)*len(METHODS), "Missing controls")
    return {(p, a, c): max(index[p, a, c, m] for m in METHODS if m != "solver")
            for p, a, c in product(PANELS, NAMES, POLICIES)}


@lru_cache(maxsize=1)
def reference():
    dev = panels()
    census = {p: sizes(dev[p]) for p in PANELS}
    require(all(sum(counts.values()) == N for p in PANELS for counts in census[p].values()),
            "Wrong panel size")
    return census, thresholds(study(), census)


def more_checks(item):
    """Recover redundant margins of the two single-sided interventions and the original."""
    for name in NAMES:
        whole = item["scores"][name]["global"]
        groups = item["controls"][name]
        for stratum, row in groups.items():
            require(max(0, row["direct"]+row["query"]-row["n"]) <= row["query_joint"]
                    <= min(row["direct"], row["query"]), "Incorrect direct intersection")
            require(row["query_and_rows"]-row["all_four"]-row["gain_with_controls"]
                    <= row["loss"]+row["both_wrong"], "Unmatched control total")
            if stratum == "different":
                require(abs(row["direct"]-row["query_old"]) <= row["query_flip"],
                        "Too few reply changes")
            else:
                require(row["direct"]+row["query"]-2*row["query_joint"] <= row["query_flip"],
                        "Correctness changed without a reply change")
        located = sum(c["gain_with_rows"] for c in groups.values())
        kept = sum(c["both_correct"] for c in groups.values())
        require(0 <= whole["rows_and_exact"]-located <= kept, "Incorrect location support")


def shifts(key, item):
    """Each paired 2x2 is evaluated on all 576 shared starts, with no question pooling."""
    for name, policy, measure in product(NAMES, POLICIES[1:], COMPARED):
        scored = item["scores"][name]
        x = scored["direct"][measure]
        y = scored[policy][measure]
        both = item["kept"][name][policy][measure]
        require(max(0, x+y-N) <= both <= min(x, y), "Broken overlap")
        yield dict(key, program=name, policy=policy, measure=measure, n=N, direct=x,
                   revised=y, kept=both, gained=y-both, lost=x-both, neither=N-x-y+both, net=y-x)


def verdict(key, item, bars):
    name, policy = "BA", "to_ab"
    s = item["scores"][name]
    baseline = s["direct"]
    changed = s[policy]
    bar = bars[key["panel"], name, policy]
    exact = changed["exact"] - baseline["exact"]
    strict = changed["strict"] - baseline["strict"]
    global_ba = s["global"]["exact"] - baseline["exact"]
    ab = item["scores"]["AB"]
    global_ab = ab["global"]["exact"] - ab["direct"]["exact"]
    require(exact == global_ba, "Conditional and unconditional BA originals disagree")
    return dict(key, exact_net=exact, strict_net=strict, strict=changed["strict"],
                best_shortcut=bar, margin=changed["strict"]-bar, above_shortcuts=int(changed["strict"] > bar),
                improvement=int(exact > 0 and strict > 0), at_90=int(10*changed["strict"] >= 9*N),
                global_AB_net=global_ab, global_gain_BA_loss_AB=int(global_ba > 0 > global_ab))


def conclusions(cells):
    tags = [(c["switch"], c["seed"], c["panel"]) for c in cells]
    require(Counter(tags) == Counter(product(STARTS, SEEDS, PANELS)), "Incomplete verdict grid")
    for switch in STARTS:
        group = [r for r in cells if r["switch"] == switch]
        count = len(group)
        gains = sum(r["improvement"] for r in group)
        beats = sum(r["above_shortcuts"] for r in group)
        strong = sum(r["at_90"] for r in group)
        yield dict(switch=switch, comparisons=count, improve=gains, above_shortcuts=beats, at_90=strong,
                   assisted=int(gains == beats == count), practical=int(strong == count),
                   global_gain_BA_loss_AB=sum(r["global_gain_BA_loss_AB"] for r in group))


def tables(readings):
    """One complete keyed collection after proof of checkpoint identity and native replay."""
    expected = list(product(STARTS, SEEDS, PANELS))
    require(set(readings) == set(expected), "Expected both forks, all seeds and both panels")
    census, bars = reference()
    rows = dict(scores=[], edits=[], changes=[], checks=[])
    for tag in expected:
        switch, seed, panel = tag
        key = dict(switch=switch, seed=seed, panel=panel)
        item = reconcile(readings[tag], census[panel])
        more_checks(item)
        for name in NAMES:
            for policy in POLICIES:
                value = {k: item["scores"][name][policy][k] for k in ("n", *METRICS)}
                floor = bars[panel, name, policy]
                rows["scores"].append(dict(key, program=name, policy=policy, **value, best_shortcut=floor,
                                           margin=value["strict"]-floor))
            for stratum in ("different", "equal"):
                c = {k: item["controls"][name][stratum][k] for k in ("n", *CROSSED)}
                rows["edits"].append(dict(key, program=name, answers=stratum, **c))
        rows["changes"].extend(shifts(key, item))
        rows["checks"].append(verdict(key, item, bars))
    rows["decisions"] = list(conclusions(rows["checks"]))
    return rows


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Repeated JSON field")
        result[key] = value
    return result


def grid(root, verify):
    """Reconcile every immutable source before drawing the first comparison."""
    readings = {}
    for switch, seed in product(STARTS, SEEDS):
        path = root/f"relabel-{switch}-{seed}.json"
        record = verify(json.loads(path.read_bytes(), object_pairs_hook=unique), root=root)
        require((record["switch"], record["seed"], record["step"]) == (switch, seed, 73728)
                and set(record["scores"]) == set(PANELS), "Wrong frozen endpoint")
        for panel in PANELS:
            readings[switch, seed, panel] = record["scores"][panel]
    return readings


def emit(root, rows, write=False):
    paths = {root/f"relabel-{name}.csv": csv_bytes(v) for name, v in rows.items()}
    if write:
        require(all(not p.exists() and not p.is_symlink() for p in paths), "Existing table")
    for path, body in paths.items():
        if write:
            with path.open("xb") as f:
                f.write(body)
        require(path.read_bytes() == body, "Different "+path.name)
    return {p.name: b.count(b"\n")-1 for p, b in paths.items()}


if __name__ == "__main__":
    from .reader_relabel_verify import ROOT, verify

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Create five tables when all are absent.")
    args = parser.parse_args()
    for filename, n in emit(ROOT, tables(grid(ROOT, verify)), args.write).items():
        print(filename, n)
