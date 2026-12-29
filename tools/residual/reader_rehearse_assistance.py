"""Compare unaided BA with a caller that presents equivalent AB operations."""

from functools import lru_cache
from itertools import product

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_substeps import panels
from .reader_prevention_timeline import index
from .reader_rehearse_fit import MILESTONES, STRICT
from .reader_rehearse_timeline import ARMS, CUT, END, N, ROOT, SEEDS, SPLITS, TIMES, emit, load
from .reader_relabel import EDITS
from .reader_relabel_controls import METHODS, references
from .reader_signal_contrasts import match

POLICIES = ("direct", "to_ab")


@lru_cache(maxsize=1)
def references96():
    """Recompute controls for each actual intervention on each small panel."""
    data = panels()
    result = {}
    for p in SPLITS:
        table = references(data[p][:8])
        for m in POLICIES:
            block = result[p, m] = table["BA"][m]
            require(set(block) == set(METHODS) and block["solver"] == {"original": N, "strict": N},
                    "Bad control population")
    return result


def controls():
    for (p, policy), methods in references96().items():
        for method in METHODS:
            yield dict(panel=p, policy=policy, method=method, n=N, **methods[method])


def bar(panel, policy):
    ref = references96()[panel, policy]
    return max(ref[m]["strict"] for m in METHODS if m != "solver")


def pair_rows(key, before, after, direct_rows_and_exact):
    """Evaluate both policies at one endpoint. Never pair different snapshots by position."""
    x = before["BA"]
    require(set(after) == {"exact", "strict", "first", "second", "both_rows", "rows_and_exact", "edits", "paired"}
            and set(after["paired"]) == {"exact", "strict"}, "Missing caller result")
    compared = {}
    for name in ("strict", "exact"):
        pair = after["paired"][name]
        require(set(pair) == {"kept", "lost", "gained"}, "Unexpected pair counts")
        compared[name] = match(pair, x[name], after[name])
    require(compared["strict"]["kept"] <= compared["exact"]["kept"]
            and compared["strict"]["neither"] >= compared["exact"]["neither"], "Impossible strict overlap")
    policy_rows, edit_rows = [], []
    for policy, r in zip(POLICIES, (x, after), strict=True):
        cols = ("first_row", "second_row", "joint") if policy == "direct" else ("first", "second", "both_rows")
        a, b, both = (r[k] for k in cols)
        e = r["exact"]
        require(all(type(n) is int and 0 <= n <= N for n in (a, b, both))
                and max(0, a+b-N) <= both <= min(a, b), "Inconsistent locations")
        low, high = max(0, e+both-N), min(e, both)
        # Native three is key and order consistency. The new field measures the intersection of row and answer hits.
        both_exact = direct_rows_and_exact if policy == "direct" else r["rows_and_exact"]
        require(type(both_exact) is int and low <= both_exact <= high, "Inconsistent location and answer")
        limit = bar(key["panel"], policy)
        policy_rows.append(dict(key, policy=policy, n=N, first=a, second=b, both_rows=both,
                                rows_and_exact=both_exact, exact=e, strict=r["strict"],
                                best_shortcut=limit, margin=r["strict"]-limit, at_90=int(r["strict"] >= STRICT)))
        require(set(r["edits"]) == set(EDITS[1:]), "Changed edit set")
        hits = []
        for edit in EDITS[1:]:
            v = r["edits"][edit]
            right, flips = v["both"], v["flips"]
            same = edit in ("order", "alternative")
            require(set(v) == {"both", "flips"} and type(right) is int and type(flips) is int
                    and 0 <= flips <= N and 0 <= right <= min(e, N-flips if same else flips),
                    "Impossible response change")
            hits.append(right)
            edit_rows.append(dict(key, policy=policy, edit=edit, n=N, same_target=int(same), **v))
        require(sum(hits)-4*e <= r["strict"] <= min(hits), "Invalid six-view count")
    gains = [dict(key, metric=m, n=N, direct=c["start"], assisted=c["end"],
                  kept=c["kept"], gained=c["gained"], lost=c["lost"], neither=c["neither"],
                  net=c["end"]-c["start"]) for m, c in compared.items()]
    return policy_rows, edit_rows, gains


def tables(reports):
    """Each arm and panel contributes one comparison at the cut and one at the end."""
    require(set(reports) == set(SEEDS), "Missing scored reader")
    out = dict(shortcuts=list(controls()), caller=[], edits=[], rewrites=[])
    for s in SEEDS:
        r = reports[s]
        require(r["seed"] == s and set(r["arms"]) == set(ARMS), "Wrong reader")
        for p, method in product(SPLITS, METHODS):
            ref = references96()[p, "direct"][method]
            for k in ("original", "strict"):
                require(r["controls"][p]["BA"][k][method] == ref[k], "Unmatched controls")
        for a in ARMS:
            rows = r["arms"][a]["rows"]
            for t, row in zip(TIMES, rows, strict=True):
                require(row["offset"] == t, "Different exposure")
                if t not in (CUT, END):
                    require(row["assisted"] == {}, "Unscheduled assistance")
                    continue
                require(set(row["assisted"]) == set(SPLITS), "Missing assisted panel")
                for p in SPLITS:
                    cell = row["assisted"][p]
                    require(set(cell) == {"to_ab", "direct_rows_and_exact"}, "Unknown rewrite")
                    key = dict(seed=s, panel=p, arm=a, offset=t)
                    parts = pair_rows(key, row["native"][p], cell["to_ab"], cell["direct_rows_and_exact"])
                    for k, values in zip(("caller", "edits", "rewrites"), parts, strict=True):
                        out[k].extend(values)
    require({k: len(v) for k, v in out.items()} == dict(shortcuts=28, caller=72, edits=360, rewrites=72),
            "Incomplete caller comparison")
    return out


def transfer(milestones, caller):
    """Apply one threshold to shared unaided successes and separate assisted endpoints."""
    modes = (("native", "BA_strict"), ("external", "strict"))
    seeds = tuple(product(SEEDS, SPLITS, ARMS))
    metrics = {m for _, m in modes}
    history = index([r for r in milestones if r["metric"] in metrics], "seed panel arm metric",
                    ((*k, m) for k in seeds for m in metrics))
    endpoint = index(caller, "seed panel arm policy offset",
                     ((*k, x, t) for k in seeds for x, t in product(POLICIES, (CUT, END))))
    rows = []
    for s, p, a in seeds:
        def record(mode, policy, first, last, n):
            limit = bar(p, policy)
            require(type(n) is int and 0 <= n <= N, "Invalid transfer score")
            rows.append(dict(seed=s, panel=p, arm=a, interface=mode, first=first, last=last, n=N,
                             strict=n, best_shortcut=limit, margin=n-limit,
                             at_90=int(n >= STRICT), passed=int(n >= STRICT and n > limit)))

        for name, m in modes:
            r = history[s, p, a, m]
            if name == "native":
                require(r["at_24576"] == endpoint[s, p, a, "direct", CUT]["strict"],
                        "Different direct controls at the last reminder")
            record(name, "direct", *MILESTONES, r["shared"])
        for t in (CUT, END):
            record("assisted", "to_ab", t, t, endpoint[s, p, a, "to_ab", t]["strict"])
    for r in rows:
        subset = [v["passed"] for v in rows
                  if (r["arm"], r["interface"], r["last"]) == (v["arm"], v["interface"], v["last"])]
        require(len(subset) == 6, "Incomplete transfer decision")
        r["all_six"] = int(all(subset))
    return rows


def summary(reports):
    from .reader_rehearse_timeline import tables as timeline

    out = tables(reports)
    out["transfer"] = transfer(timeline(reports)["milestones"], out["caller"])
    return out


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    results = summary(load(ROOT))
    emit(results, args.write)
    for name, data in results.items():
        print(name, len(data))
