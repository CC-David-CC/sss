"""Track individual reads, stopped paths and retained groups across continued VFCC practice."""

import argparse
from itertools import product
import json

from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from .reader_ba_diagnostic import locations
from .reader_call_windows import side
from .reader_key_emission import calls, destinations
from .reader_substeps import require
from .reader_substeps_fields import ROOT
from .reader_substeps_lag_loss import csv_bytes
from .reader_substeps_order_windows import check_transition
from .reader_substeps_paired import ARCHES
from .reader_substeps_trajectories import history, linked


def retained(cells):
    """Use only adjacent measured intersections. Never assume independent starts."""
    require(len(cells) == 4, "Expected four full probes")
    n = cells[0]["membership"]["n"]
    strict = [c["membership"]["strict"] for c in cells]
    require(type(n) is int and n > 0 and all(c["membership"]["n"] == n for c in cells)
            and all(type(v) is int and 0 <= v <= n for v in strict), "Unmatched population")
    prior, first, last = [check_transition(a, b, c["change"], n)
                          for a, b, c in zip(strict[:-1], strict[1:], cells[1:], strict=True)]
    # 49,152 -> 61,440 -> 73,728. Both intersections lie in the middle successes.
    old, mid = strict[1:3]
    left, right = first["retained"], last["retained"]
    low, high = max(0, left+right-mid), min(left, right)
    # Of the newly correct starts at 49,152, how many can remain correct?
    # Bound surviving at the next check and at both later checks separately.
    new = prior["gained"]
    other = old-new
    limit = (9*n+9)//10
    return dict(n=n, threshold=limit, anchor=strict[1], middle=mid, end=strict[3],
                anchor_new=new, first_kept=left, first_gained=first["gained"], first_lost=first["lost"],
                last_kept=right, last_gained=last["gained"], last_lost=last["lost"],
                first_pass=int(left >= limit), last_pass=int(right >= limit),
                all_min=low, all_max=high, all_confirmed=int(low >= limit),
                new_through_middle_min=max(0, left-other), new_through_middle_max=min(left, new),
                new_through_end_min=max(0, low-other), new_through_end_max=min(new, high))


def cell(panel, family, method):
    if method == "native":
        return panel["native"]["cells"][family]
    prompt, mode = method.split("_")
    return panel["reuse"][prompt][mode][family]


def components(panel, n):
    """Distinguish the reader's first call, A at its true key and the executed path."""
    parts = dict(calls(panel, 2*n))
    out = {}
    for label, prompt in (("value", "26"), ("key", "30")):
        row = side(panel, prompt, parts[prompt], n)
        require(row["a"] == parts["26"]["a_correct"], "Changed true A input census")
        out.update({label+"_"+k: v for k, v in row.items()})
    native = cell(panel, "omitted", "native")
    require(native["membership"]["n"] == n, "Unexpected BA population")
    ranks = locations(native, "native")
    exact = native["stages"][-1]["exact"]
    require(ranks["exact_both"] <= min(exact, ranks["both"]), "Bad location counts")
    out.update(native_exact=exact, native_strict=native["membership"]["strict"],
               first=ranks["first"], second=ranks["second"], joint=ranks["both"],
               joint_exact=ranks["exact_both"])
    return out


METHODS = ("native", "26_free", "30_free", "26_shift", "26_original", "30_shift", "30_original")


def describe(series):
    """Endpoint-only probes. V has a shorter interval and its own table."""
    yield from (("field", p, retained([q["fields"][p] for q in series])) for p in ("29", "30"))
    for name in ("coincide", "conflict"):
        yield "selection", name, retained([q["selection"][name] for q in series])
    for family, method in product(("familiar", "omitted"), METHODS):
        yield family, method, retained([cell(q, family, method) for q in series])


def compare(totals, held):
    """Require each result on both panels before counting a reader."""
    require(set(totals) == {"validation", "fresh"}, "Missing development panel")
    f, v = totals["fresh"], totals["validation"]
    a, b = f[held], v[held]
    x, y = f["native"], v["native"]
    require(all(r["n"] == 576 for r in (a, b, x, y)), "Different BA populations")
    out = {}
    for part in ("first", "last"):
        d = a[part+"_kept"]-x[part+"_kept"]
        e = b[part+"_kept"]-y[part+"_kept"]
        out.update({part+"_fresh": d, part+"_validation": e,
                    part+"_caller_advantage": int(min(d, e) > 0),
                    part+"_native_advantage": int(max(d, e) < 0),
                    part+"_caller_gate": min(a[part+"_pass"], b[part+"_pass"]),
                    part+"_native_gate": min(x[part+"_pass"], y[part+"_pass"])})
    return out


def value_series(blocks, split):
    """The standalone V membership compares consecutive probes 3,072 updates apart."""
    items = [q for b in blocks for q in b["rows"] if 36864 <= q["step"] <= 73728]
    require([q["step"] for q in items] == list(range(36864, 73729, 3072)), "Missing V reading")
    previous = items[0]["scores"][split]["fields"]["26"]["membership"]
    for row in items[1:]:
        cell = row["scores"][split]["fields"]["26"]
        new = cell["membership"]
        require(new["n"] == previous["n"], "Different V population")
        delta = check_transition(previous["strict"], new["strict"], cell["change"], new["n"])
        last = cell["stages"][-1]
        require(0 <= new["strict"] <= last["exact"] <= last["stop"] <= new["n"]
                and 0 <= cell["block4"]["right"] <= new["n"], "Bad V counts")
        yield dict(step=row["step"], n=new["n"], strict=new["strict"], exact=last["exact"],
                   row=cell["block4"]["right"], stop=last["stop"], **delta)
        previous = new


def outcomes(panel):
    """Stopped answers and both-call paths are separate outcomes on the same starts."""
    for family in ("familiar", "omitted"):
        ref = cell(panel, family, "native")
        n = ref["membership"]["n"]
        for method in METHODS:
            score = cell(panel, family, method)
            m = score["membership"]
            native = method == "native"
            z = score["stages"][-1] if native else score
            require(all(type(v) is int for v in (m["n"], m["strict"], z["strict"], z["exact"], z["stop"]))
                    and m["n"] == n and 0 <= m["strict"] <= z["strict"] <= z["exact"] <= z["stop"] <= n,
                    "Different panel totals")
            if native:
                ranks = locations(ref, "native")
                require(m["strict"] == z["strict"] and z["common"]["families"] == n,
                        "Unmatched native groups")
            else:
                free = cell(panel, family, method[:2]+"_free")
                # When the caller deliberately uses the starting key, a second
                # answer can still be correct after an invalid first response.
                eligible = n if method.endswith("_original") else z["valid"]
                require(all(type(z[k]) is int for k in ("both", "first", "valid", "lost_after_first"))
                        and 0 <= m["strict"] <= z["both"] <= min(z["exact"], z["first"])
                        and z["lost_after_first"]+z["exact"] <= eligible
                        and z["both"]+z["lost_after_first"] == z["first"] <= z["valid"] <= n
                        and z["first"] == free["first"] and z["valid"] == free["valid"],
                        "Inconsistent caller counts")
            yield dict(family=family, method=method, n=n, final=z["exact"], stop=z["stop"],
                       final_six=z["strict"], success=z["exact"] if native else z["both"],
                       six=m["strict"], first=None if native else z["first"],
                       valid=None if native else z["valid"],
                       final_only=None if native else z["exact"]-z["both"],
                       lost_after_first=None if native else z["lost_after_first"],
                       first_row=ranks["first"] if native else None,
                       second_row=ranks["second"] if native else None,
                       joint_rows=ranks["both"] if native else None,
                       joint_exact=ranks["exact_both"] if native else None)


def benchmarks(panel):
    """Single-call fields and composition controls. There is no blind-data access."""
    sources = list(panel["fields"].items()) + list(panel["native"]["cells"].items())
    for task, obj in sources:
        n = obj["membership"]["n"]
        cases = [("reader", obj["stages"][-1])]
        cases += [(name, obj["controls"][name]) for name in ("solver", "blind", "constant", "shifted")]
        for method, q in cases:
            require(all(type(q[k]) is int for k in ("strict", "exact", "stop"))
                    and 0 <= q["strict"] <= q["exact"] <= q["stop"] <= n, "Bad benchmark totals")
            if method == "solver":
                require(q["strict"] == n, "Solver did not pass")
            if method == "reader":
                require(q["strict"] == obj["membership"]["strict"], "Changed single-call count")
            yield dict(task=task, method=method, n=n, exact=q["exact"], strict=q["strict"],
                       stop=q["stop"], row=(obj["block4"]["right"] if
                                             task in ("26", "29", "30") and method == "reader" else None))


def study():
    """Start from the full registered history. Verify both new blocks in order."""
    from .reader_interleaved import verify

    tables = panels()
    for pairs in tables.values():
        for a, b in pairs:
            require(destinations(a) == destinations(b), "Changed B permutation")
    output = {name: [] for name in ("retention", "components", "comparisons", "paired", "values", "outcomes", "controls")}
    for seed in SEEDS:
        results = {}
        ref = None
        for arch in ARCHES:
            blocks = history(seed, arch, "interleaved")
            for end in (61440, 73728):
                path = ROOT/f"compare-{seed}-{arch}-interleaved-{end}.json"
                block = verify(json.loads(path.read_bytes()), blocks[-1])
                require(block["rows"][-1]["step"] == end, "Wrong endpoint")
                blocks.append(block)
            if ref is not None:
                for x, y in zip(ref, blocks, strict=True):
                    linked(x, y)
            ref = blocks
            held = {}
            key = dict(seed=seed, arch=arch)
            for split, pairs in tables.items():
                panel = dict(**key, panel=split)
                output["values"].extend(dict(**panel, **z) for z in value_series(blocks, split))
                points = [b["rows"][-1] for b in blocks[-4:]]
                require([q["step"] for q in points] == [36864, 49152, 61440, 73728], "Wrong clocks")
                series = [q["scores"][split] for q in points]
                for q, item in zip(points, series, strict=True):
                    output["components"].append(dict(**panel, step=q["step"], **components(item, 12*len(pairs))))
                    for name, function in (("outcomes", outcomes), ("controls", benchmarks)):
                        output[name].extend(dict(**panel, step=q["step"], **r) for r in function(item))
                for family, method, counts in describe(series):
                    output["retention"].append(dict(**panel, family=family, method=method, **counts))
                    results[arch, split, family, method] = counts
                    if family == "omitted" and split != "practice":
                        held.setdefault(split, {})[method] = counts
            for caller in ("26_free", "30_free"):
                output["comparisons"].append(dict(**key, caller=caller, **compare(held, caller)))
        for split, family, method in product(tables, ("familiar", "omitted"), METHODS):
            a, b = [results[m, split, family, method] for m in ("packet", "sequence")]
            require(a["n"] == b["n"], "Architecture denominators differ")
            diffs = {k: a[k]-b[k] for k in ("anchor", "first_kept", "middle", "last_kept", "end")}
            output["paired"].append(dict(seed=seed, panel=split, family=family, method=method, **diffs))
    require([len(x) for x in output.values()] == [324, 72, 12, 126, 216, 1008, 1800], "Incomplete comparison")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, table in study().items():
        output = ROOT/f"interleaved-{name}.csv"
        body = csv_bytes(table)
        if args.write:
            with output.open("xb") as sink:
                sink.write(body)
        require(output.read_bytes() == body, "Changed "+name)
        print(name, len(table))
