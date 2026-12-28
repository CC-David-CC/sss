"""Same-seed contrasts between the field endpoint and its composition child."""

import argparse
from itertools import product
import json

from sss.suites.ascii_school.reader_key_rank import SEEDS, require
from sss.suites.ascii_school.reader_output import ARMS, CELLS
from .reader_key_verify import EDITS, EVENTS, N, PANELS, PROGRAMS
from .reader_substeps_fields import ROOT
from .reader_substeps_lag_loss import csv_bytes
from .reader_switch_timeline import components, partition


TRIALS = (("PP", "PC"), ("CC", "CP"))  # Own output to borrowed output, at fixed body.


def contrast(cells):
    """CP denotes the child body with the earlier readout. Differences are signed."""
    require(isinstance(cells, dict) and set(cells) == set(CELLS), "Expected one matched square")
    pp, pc, cp, cc = cells["PP"], cells["PC"], cells["CP"], cells["CC"]
    require(all(type(n) is int and 0 <= n <= N for n in cells.values()), "Invalid observation")
    return dict(pp=pp, pc=pc, cp=cp, cc=cc, cp_minus_cc=cp-cc, pp_minus_pc=pp-pc,
                pp_minus_cp=pp-cp, pc_minus_cc=pc-cc, cp_minus_pc=cp-pc,
                change_in_output_effect=(cp-cc)-(pp-pc))


def transition(before, after, paired):
    """Recover the matched 2 by 2 table without inferring overlap from the totals."""
    require(isinstance(paired, dict) and set(paired) == {"kept", "lost", "gained"}
            and all(type(v) is int for v in paired.values()), "Missing paired counts")
    kept, lost, gained = (paired[k] for k in ("kept", "lost", "gained"))
    neither = N-kept-lost-gained
    require(all(type(v) is int and 0 <= v <= N for v in (before, after, kept, lost, gained, neither))
            and kept+lost == before and kept+gained == after, "Impossible paired transition")
    return dict(before=before, after=after, kept=kept, lost=lost, gained=gained,
                neither=neither, net=gained-lost, same_successes=int(lost+gained == 0))


def summary(panel):
    """One row for a seed, panel and cell. A is checked at the true key."""
    result = components(panel, N)
    for k in ("direct", "restricted", "toggled", "value"):
        result[k+"_final"] = result[k+"_path"]+result[k+"_final_only"]
    return result


def standalone(item):
    value, r = item["value"], item["self"]
    free, keys = r["full"], r["keys"]
    require(r["n"] == N and r["fixed"] == N//12, "Different key population")
    return dict(**partition(r), row=r["row"], legal=free["in_range"], symbol=free["correct"],
                stop=free["stop"], within_keys=keys["correct"], restricted_stop=keys["stop"],
                restricted=keys["exact"], fixed=r["fixed"], shifted=r["shifted"],
                shifted_stopped=r["shifted_stopped"], identity=item["identity"],
                beats_symbol=int(keys["correct"] > max(r["fixed"], r["shifted"])),
                beats_stopped=int(keys["exact"] > max(r["fixed"], r["shifted_stopped"])),
                identity_margin=r["identity_margin"], type_margin=r["type_margin"],
                value_row=value["row"], value_symbol=value["symbol"], value_stop=value["stop"],
                value=value["exact"])


def decision(rows):
    """Compare free CP to free CC and to CP's toggled restricted handoff on both outcomes."""
    out = {}
    for key, tag in (("path", "original"), ("group", "strict")):
        def get(cell):
            return rows[cell]["direct_"+key]

        control = rows["CP"]["toggled_"+key]
        out.update({tag+"_cc": get("CC"), tag+"_cp": get("CP"), tag+"_toggle": control,
                    tag+"_cp_minus_cc": get("CP")-get("CC"), tag+"_cp_minus_toggle": get("CP")-control,
                    tag+"_short_of_pp": get("PP")-get("CP"),
                    tag+"_pass": int(get("CP") > max(get("CC"), control))})
    return dict(**out, advantage=min(out["original_pass"], out["strict_pass"]))


def path_rows(scores):
    for program, mode in product(PROGRAMS, ARMS):
        r = scores["programs"][program]["arms"][mode]
        second = scores["operations"][program[1]]["value"]["exact"]
        require(r["n"] == N and r["exact"] == r["both"]+r["final_only"]
                and r["path_strict"] <= min(r["strict"], r["both"])
                and max(0, second+r["first"]-N) <= r["both"] <= min(second, r["first"]),
                "Invalid path overlap")
        out = dict(program=program, arm=mode, first=r["first"], second_at_true=second,
                   valid=r["valid"], both=r["both"], final_only=r["final_only"], final=r["exact"],
                   group=r["path_strict"], final_group=r["strict"])
        for edit in EDITS:
            view = r["edits"][edit]
            for field in ("accepted", "accepted_flips", "path_both", "both", "flips"):
                out[edit+"_"+field] = view[field]
        yield out


def changes(left, right):
    for name in "AB":
        for kind in ("self", "value"):
            first, second = (q["operations"][name][kind]["row"] for q in (left, right))
            require(first == second, "Output substitution changed initial row count")
    for program, mode in product(PROGRAMS, ARMS):
        a, b = (q["programs"][program]["arms"][mode] for q in (left, right))
        require("change" not in a and set(b.get("change", {})) == set(EVENTS), "Missing direction")
        for view, label in EVENTS.items():
            counts = transition(a[label], b[label], b["change"][view])
            yield dict(program=program, arm=mode, view=view, **counts)


def tables(records):
    """Reduce all three already verified reports together. Do not allow partial averages."""
    require(set(records) == set(SEEDS), "Need all three readers")
    counts, paths, pairs, differences = [], [], [], []
    keys, decisions = [], []
    for seed, panel in product(SEEDS, PANELS):
        report = records[seed]
        require(report["seed"] == seed and set(report["cells"]) == set(CELLS), "Incomplete square")
        scores, outcomes = {}, {}
        common = dict(seed=seed, panel=panel, n=N)
        for cell in CELLS:
            item = report["cells"][cell]
            body = report["sources"][cell[0]]
            donor = report["sources"][cell[1]]
            require(item["body"] == body["model"] and item["readout"] == donor["readout"],
                    "Wrong body or scoring weights")
            q = scores[cell] = item["scores"][panel]
            outcomes[cell] = summary(q)
            counts.append(dict(**common, cell=cell, **outcomes[cell]))
            for operation in "AB":
                r = standalone(q["operations"][operation])
                keys.append(dict(**common, cell=cell, operation=operation, **r))
            paths.extend(dict(**common, cell=cell, **row) for row in path_rows(q))
        decisions.append(dict(**common, **decision(outcomes)))
        for left, right in TRIALS:
            pairs.extend(dict(**common, start=left, end=right, **row)
                         for row in changes(scores[left], scores[right]))
        for metric in outcomes["PP"]:
            square = {k: v[metric] for k, v in outcomes.items()}
            differences.append(dict(**common, metric=metric, **contrast(square)))
    require((len(counts), len(paths), len(pairs)) == (24, 576, 576), "Incomplete rows")
    return dict(counts=counts, keys=keys, paths=paths, pairs=pairs,
                differences=differences, decisions=decisions)


def study():
    from .reader_output import verify

    return tables({s: verify(json.loads((ROOT/f"output-{s}.json").read_bytes()), root=ROOT)
                   for s in SEEDS})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, rows in study().items():
        path = ROOT/f"output-{name}.csv"
        blob = csv_bytes(rows)
        if args.write:
            with path.open("xb") as stream:
                stream.write(blob)
        require(path.read_bytes() == blob, "Different "+name)
        print(name, len(rows))
