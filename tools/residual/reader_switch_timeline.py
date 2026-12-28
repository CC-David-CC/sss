"""Diagnose a change in a handoff only on verified, matched late-switch histories."""

import argparse
from itertools import product
import json

from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_substeps import require
from .reader_substeps_fields import ROOT
from .reader_substeps_lag_loss import csv_bytes


OFFSETS = (0, 1, 8, 32, 128, 512, 1536, 3072)
PANELS = ("fresh", "validation")
N = 96
METRICS = (
    "b_row", "b_legal", "b_returned", "b_ranked", "b_restricted", "b_value", "a_value",
    "direct_path", "restricted_path", "value_path", "toggled_path",
    "direct_group", "restricted_group", "value_group",
)


def partition(result):
    """Partition requests. A legal free choice must keep its own symbol and stop."""
    full, keys, n = (result[k] for k in ("full", "keys", "n"))
    require(type(n) is int and n > 0 and keys["in_range"] == n, "Bad key population")
    for r in (full, keys):
        legal, correct, stop, exact = (r[k] for k in ("in_range", "correct", "stop", "exact"))
        require(all(type(x) is int for x in (legal, correct, stop, exact))
                and 0 <= correct <= legal <= n and 0 <= stop <= n
                and max(0, correct+stop-n) <= exact <= min(correct, stop), "Invalid response counts")
    outside = n-full["in_range"]
    recovered = keys["exact"]-full["exact"]
    ranked = keys["correct"]-full["correct"]
    bins = dict(returned=full["exact"], legal_missing_stop=full["correct"]-full["exact"],
                legal_wrong=full["in_range"]-full["correct"], recovered=recovered,
                outside_missing_stop=ranked-recovered, outside_wrong=outside-ranked)
    require(sum(bins.values()) == n and min(bins.values()) >= 0, "Incompatible key rankings")
    # Conditional on a legal choice, stopped errors must also agree. Restricted
    # errors outside the legal subset can account for at most outside_wrong.
    free_bad_stops = full["stop"]-full["exact"]
    limited_bad_stops = keys["stop"]-keys["exact"]
    lo = max(0, free_bad_stops-outside, limited_bad_stops-bins["outside_wrong"])
    hi = min(bins["legal_wrong"], free_bad_stops, limited_bad_stops)
    require(lo <= hi, "Incompatible stop counts")
    return bins


def bracket(series):
    """Bracket the first observed drop from the initial count, with any later return."""
    require(len(series) == len(OFFSETS) and all(type(x) is int and 0 <= x <= N for x in series),
            "Missing or invalid timeline")
    first = next((i for i, n in enumerate(series) if n < series[0]), None)
    prior = drop = returned = rebound = None
    if first is not None:
        prior, drop = OFFSETS[first-1:first+1]
        returned = next((OFFSETS[i] for i in range(first+1, len(series)) if series[i] >= series[0]), None)
        rebound = next((OFFSETS[i] for i in range(first+1, len(series)) if series[i] > series[i-1]), None)
    return dict(initial=series[0], previous=prior, first_below=drop, first_rise_after=rebound,
                back_to_initial=returned, final=series[-1], net=series[-1]-series[0])


def timings(rows):
    """Keep development panels separate and report ties. Count signs without averaging."""
    grid = {}
    order = list(product(SEEDS, PANELS, OFFSETS))
    for row in rows:
        key = row["seed"], row["panel"], row["offset"]
        require(key not in grid and key in order, "Duplicate or unknown reading")
        grid[key] = row
    require(len(grid) == len(order), "Missing reading")
    drops, deltas, signs = [], [], []
    for metric in METRICS:
        for seed, panel in product(SEEDS, PANELS):
            series = [grid[seed, panel, k][metric] for k in OFFSETS]
            drops.append(dict(seed=seed, panel=panel, metric=metric, **bracket(series)))
        for a, b in zip(OFFSETS[:-1], OFFSETS[1:], strict=True):
            changes = []
            for seed, panel in product(SEEDS, PANELS):
                def score(i):
                    return grid[seed, panel, i][metric]
                step, net = score(b)-score(a), score(b)-score(0)
                deltas.append(dict(seed=seed, panel=panel, metric=metric, earlier=a, later=b,
                                   before=score(a), after=score(b), change=step, from_initial=net))
                changes.append((step, net))
            for kind, values in zip(("adjacent", "from_initial"), zip(*changes), strict=True):
                up = sum(v > 0 for v in values)
                down = sum(v < 0 for v in values)
                signs.append(dict(metric=metric, comparison=kind, earlier=a if kind == "adjacent" else 0,
                                  later=b, low=min(values), high=max(values), up=up, down=down,
                                  ties=len(values)-up-down, shared_up=int(min(values) > 0),
                                  shared_down=int(max(values) < 0)))
    return dict(drops=drops, deltas=deltas, signs=signs)


def components(q, n=N):
    """Link the independent second call to the first on the same starts."""
    arm = q["programs"]["BA"]["arms"]
    a, b = (q["operations"][op] for op in "AB")
    r = b["self"]
    require(r["n"] == a["self"]["n"] == n, "Different component panels")
    p = partition(r)
    second = a["value"]["exact"]
    require(arm["true"]["both"] == arm["true"]["exact"] == second
            and arm["swap"]["both"] == 0, "Independent second call mismatch")
    totals = dict(b_row=r["row"], b_legal=r["full"]["in_range"], b_returned=p["returned"],
                  b_ranked=r["keys"]["correct"], b_restricted=r["keys"]["exact"],
                  b_value=b["value"]["exact"], a_value=second)
    for name, key in (("direct", "self_full"), ("restricted", "self_keys"),
                      ("value", "value"), ("toggled", "toggled")):
        c = arm[key]
        first = r["shifted_stopped"] if name == "toggled" else totals[
            {"direct": "b_returned", "restricted": "b_restricted", "value": "b_value"}[name]]
        count = c["both"]
        require(c["first"] == first and c["n"] == n
                and max(0, first+second-n) <= count <= min(first, second)
                and 0 <= c["path_strict"] <= count and c["exact"] == count+c["final_only"]
                and 0 <= c["final_only"] <= c["valid"]-first <= n-first,
                "Incompatible path counts")
        totals[name+"_path"] = count
        totals[name+"_group"] = c["path_strict"]
        totals[name+"_final_only"] = c["final_only"]
    require(totals["direct_path"] <= totals["restricted_path"]
            and totals["direct_group"] <= totals["restricted_group"]
            and totals["restricted_path"]+totals["toggled_path"] <= second, "Path containment violated")
    return totals


def decomposition(item):
    r, val = item["self"], item["value"]
    f, k = r["full"], r["keys"]
    bins = partition(r)
    require(r["n"] == N and r["fixed"] == N//12, "Wrong control size")
    return dict(**bins, first_row=r["row"], legal=f["in_range"], free_symbol=f["correct"],
                free_stop=f["stop"], among_keys=k["correct"], restricted_stop=k["stop"],
                stopped_key=k["exact"], zero=r["fixed"], flipped=r["shifted"],
                flipped_stop=r["shifted_stopped"], identity=item["identity"],
                symbol_delta_fixed=k["correct"]-r["fixed"], symbol_delta_flipped=k["correct"]-r["shifted"],
                stopped_delta_fixed=k["exact"]-r["fixed"], stopped_delta_flipped=k["exact"]-r["shifted_stopped"],
                identity_margin=r["identity_margin"], type_margin=r["type_margin"],
                conflict=r["conflict"]["n"], conflict_free_key=r["conflict"]["full"]["key"],
                conflict_free_destination=r["conflict"]["full"]["destination"],
                conflict_restricted_key=r["conflict"]["keys"]["key"],
                conflict_restricted_destination=r["conflict"]["keys"]["destination"],
                value_row=val["row"], value_symbol=val["symbol"], value_stop=val["stop"], value=val["exact"])


def paths(panel):
    for program in ("AA", "AB", "BA", "BB"):
        arms = panel["programs"][program]["arms"]
        second = panel["operations"][program[1]]["value"]["exact"]
        require(arms["true"]["both"] == second, "Independent second call changed")
        for mode in ("value", "self_full", "self_keys", "toggled", "true", "swap"):
            r = arms[mode]
            d = dict(program=program, arm=mode, valid=r["valid"], first=r["first"],
                     final=r["exact"], final_only=r["final_only"], group_final=r["strict"],
                     both=r["both"], group=r["path_strict"], second_at_true=second,
                     first_only=r["first"]-r["both"], second_only=second-r["both"],
                     neither=N+r["both"]-r["first"]-second)
            require(min(d[k] for k in ("first_only", "second_only", "neither")) >= 0,
                    "Inconsistent call partition")
            for view in ("original", "strict"):
                for label in ("kept", "lost", "gained"):
                    d[view+"_"+label] = r["change"][view][label] if "change" in r else None
            yield d


def study():
    """Read three complete histories only after the original verifier accepts each one."""
    from sss.suites.ascii_school.reader_switch_early import endpoints
    from .reader_switch_early import verify

    series, decoding, calls = [], [], []
    for seed in SEEDS:
        parent, child, _ = endpoints(ROOT, seed)
        path = ROOT/f"switch-early-{seed}.json"
        report = verify(json.loads(path.read_bytes()), parent, child)
        require(report["seed"] == seed, "Changed seed")
        for k, row in zip(OFFSETS, report["rows"], strict=True):
            require(row["offset"] == k, "Different sample")
            for panel in PANELS:
                q = row["scores"][panel]
                common = dict(seed=seed, panel=panel, step=row["step"], offset=k, n=N)
                series.append(dict(**common, **components(q)))
                for op in ("A", "B"):
                    decoding.append(dict(**common, operation=op, **decomposition(q["operations"][op])))
                calls.extend(dict(**common, **record) for record in paths(q))
    require((len(series), len(decoding), len(calls)) == (48, 96, 1152), "Incomplete series")
    return dict(series=series, decoding=decoding, paths=calls, **timings(series))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    for name, rows in study().items():
        b = csv_bytes(rows)
        out = ROOT/f"switch-early-{name}.csv"
        if args.write:
            with out.open("xb") as f:
                f.write(b)
        require(out.read_bytes() == b, "Different "+name)
        print(name, len(rows))
