"""Decompose a reminder effect into preserved, recovered and newly passed starts."""

from itertools import product

from sss.suites.ascii_school.reader_key_rank import require
from .reader_keep_effects import AFTER, SEEDS, SPLITS, decisions, paired
from .reader_prevention_timeline import index
from .reader_rehearse_fit import FAMILIAR
from .reader_rehearse_timeline import ARMS, COMMON, HISTORIES, JOINT, METRICS, N, START, CUT
from .reader_signal_contrasts import direction
from .reader_sustain_timeline import nested

GROUPS = ("current", "passed", "missed", "continuous")
SIZES = dict(partition=9072, progress=2268, familiar=162, signs=1512, gates=8)


def references(reports):
    """Use the full historical observations for every seed and original lesson."""
    require(reports.keys() == set(SEEDS), "Incomplete REHEARSE set")
    cells = {}
    for seed in SEEDS:
        r = reports[seed]
        require(type(r["seed"]) is int and r["seed"] == seed, "Wrong field parent")
        solo = index(r["histories"], "arm panel metric", product(ARMS, SPLITS, METRICS))
        joint = index(r["cohistories"], "arm panel external native",
                      ((a, p, x, y) for a, p, (x, y) in product(ARMS, SPLITS, JOINT)))
        for (a, p, m), row in solo.items():
            cells[seed, a, p, m] = row["counts"]
        for (a, p, x, y), row in joint.items():
            cells[seed, a, p, COMMON[x, y]] = row["counts"]
    return cells


def changes(rows):
    """A pass can be continuous, a return, or a pass on a start missed at the fork."""
    current, positive, negative, safe = (rows[k] for k in GROUPS)
    details = {}
    for side in ("discard", "keep"):
        retained = safe[side]
        recovered = positive[side]-retained
        new = negative[side]
        require(retained+recovered+new == current[side] and min(retained, recovered, new) >= 0,
                "Overcounted retained starts")
        details.update({side: current[side], side+"_continuous": retained,
                        side+"_returned": recovered, side+"_added": new})
    net, protected, returned, added = (current["net"], safe["net"],
                                       positive["net"]-safe["net"], negative["net"])
    require(net == protected+returned+added, "Overcounted gains")
    return dict(n=N, initial=positive["n"], **details, net=net, continuous=protected, returned=returned, added=added)


def familiar(effects):
    """Compare the three familiar programs as originals, retaining losses on each."""
    rows = []
    for s, a, p, t in product(SEEDS, ARMS, SPLITS, AFTER):
        one = {m: effects[s, a, p, m, t, "current"] for m in FAMILIAR}
        summary = {k: sum(v[k] for v in one.values()) for k in one["AA"]}
        require(summary["n"] == 3*N and summary["net"] == summary["keep_only"]-summary["discard_only"],
                "Invalid program accounting")
        separate = {m: v["net"] for m, v in one.items()}
        decline = sum(n < 0 for n in separate.values())
        rows.append(dict(seed=s, arm=a, panel=p, elapsed=t, step=START+CUT+t, **summary,
                         **separate, lower_programs=decline, endpoint_flag=int(t == AFTER[-1] and decline > 0)))
    return rows


def tables(prior, forks):
    """Input keys are (seed, lesson, panel, metric). Values are sparse paired histograms."""
    old = references(prior)
    require(forks.keys() == old.keys(), "Incomplete matched forks")
    effects = {}
    out = {k: [] for k in SIZES}
    for s, a, p in product(SEEDS, ARMS, SPLITS):
        for m in HISTORIES:
            key = (s, a, p, m)
            for t, rows in paired(forks[key], old[key], a == "sham"):
                tag = dict(seed=s, arm=a, panel=p, metric=m, elapsed=t, step=START+CUT+t)
                for cohort, r in rows.items():
                    effects[(*key, t, cohort)] = r
                    out["partition"].append(dict(**tag, cohort=cohort, **r))
                out["progress"].append(dict(**tag, **changes(rows)))
        for t, group, attr in product(AFTER, ("current", "continuous", "passed"), ("discard", "keep", "both")):
            nested({m: effects[s, a, p, m, t, group][attr] for m in HISTORIES})

    for a, m, t, g in product(ARMS, HISTORIES, AFTER, GROUPS):
        values = [effects[s, a, p, m, t, g]["net"] for s, p in product(SEEDS, SPLITS)]
        out["signs"].append(dict(arm=a, metric=m, elapsed=t, cohort=g, **direction(values)))
    out["familiar"] = familiar(effects)
    out["gates"] = decisions(effects)
    require({k: len(v) for k, v in out.items()} == SIZES, "Unexpected table dimensions")
    return out
