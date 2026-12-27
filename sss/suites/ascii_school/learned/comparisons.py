"""Pairing and retention across actual registered groups, independent of PyTorch."""

from collections import Counter
from itertools import product
from statistics import mean

from sss.records import digest
from .curriculum import COMMON, block, program
from .diagnose import need
from .grading import METRICS
from .statistics import report_change


def decode(row):
    records = {(t, k, op, label): flags for t, k, op, label, flags in row["groups"]}
    need(len(records) == len(row["groups"]) == row["scores"]["all"]["groups"]
         and digest(list(records)) == row["ids"] and digest(row["events"]) == row["decisions"],
         "Changed episode identities")
    need(len(row["events"]) == 6*len(records), "Missing or repeated view")
    need(sum(call[8] for view in row["events"] for call in view) == row["cost"]["calls"],
         "Missing calls")
    for field in METRICS:
        need(all(type(a[field]) is bool for a in records.values())
             and sum(a[field] for a in records.values()) == row["scores"]["all"][field], "Wrong total")
    return records


def select(records, name, arm="balanced"):
    if name == "all":
        return records
    if name in ("held", "familiar"):
        if arm == "curriculum":
            arm = "balanced"
        known = set(map(program, block(arm)))
        return {k: v for k, v in records.items() if (k[2] in known) == (name == "familiar")}
    if name == "common":
        return {k: v for k, v in records.items() if k[2] in COMMON}
    if name in ("same_table", "cross_table"):
        def same(seq):
            return (seq[0] in "AB") == (seq[1] in "AB")
        return {k: v for k, v in records.items() if same(k[2]) == (name == "same_table")}
    return {k: v for k, v in records.items() if k[3] == name}


def metric(selection, name="strict"):
    need(name in METRICS, "Unknown score")
    return {k: flags[name] for k, flags in selection.items()}


def retained(a, b, name="strict"):
    need(a and a.keys() == b.keys(), "Nonidentical paired groups")
    return {k: a[k][name] and b[k][name] for k in a}


def pair(left, right, name="strict", *, detailed=True):
    return report_change(metric(left, name), metric(right, name), detailed=detailed)


def compare(first, second, selections, *, arm="balanced"):
    a, b = decode(first), decode(second)
    need(first["ids"] == second["ids"], "Order mismatch")
    result = {}
    for name in selections:
        l, r = [select(x, name, arm) for x in (a, b)]
        score = pair(l, r)
        count = len(l)
        result[name] = dict(before={k: sum(v[k] for v in l.values()) for k in METRICS},
                            after={k: sum(v[k] for v in r.values()) for k in METRICS},
                            strict=score, original=pair(l, r, "original", detailed=False), n=count,
                            gate=10*score["retained"] >= 9*count)
    return result


def interaction(before1, after1, before2, after2, names):
    """B minus A, same episodes, both must pass the two readings."""
    raw = before1, after1, before2, after2
    need(len({v["ids"] for v in raw}) == 1, "Mismatched differences")
    inputs = [decode(v) for v in raw]
    result = {}
    for k in names:
        x, y, u, v = [select(s, k) for s in inputs]
        left, right = retained(x, y), retained(u, v)
        result[k] = dict(left=sum(left.values()), right=sum(right.values()), n=len(x),
                         **report_change(left, right, detailed=True))
    return result


def four_arms(concentrated, balanced):
    def labels(arm):
        return sorted(set(map(program, block(arm))))
    for entry in (*concentrated, *balanced):
        sample = decode(entry)
        counts = Counter(k[2] for k in sample)
        need(len(counts) == 16 and set(counts) == set(map(program, product(range(4), repeat=2)))
             and len(set(counts.values())) == 1, "Partial or unbalanced matrix")
    need(all(len(labels(a)) == 8 for a in ("balanced", "concentrated")), "Wrong training classes")
    stats = interaction(*concentrated, *balanced, (*COMMON, "common", "same_table", "cross_table"))
    change = mean(stats[name]["delta"]["mean"] for name in COMMON)
    need(abs(change-stats["common"]["delta"]["mean"]) < 1e-12, "Different macro denominator")
    return dict(macro=change, matched=stats)


def bridge_contrast(left, right):
    """Compare both representations with a fixed policy, separately at both primary readings."""
    need(len(left) == len(right) == 2, "Need the two registered readings")
    outcomes = interaction(*left, *right, ("held", "common", "familiar", *COMMON))
    channels = []
    for a, b in zip(left, right, strict=True):
        need((a["channel"], b["channel"]) == ("token", "latent") and
             a["intervention"] == b["intervention"] == "unchanged", "Unmatched transport")
        n = len(a["events"])
        need(len(b["events"]) == n, "Different coverage")
        stopped = lambda row: (row[-1][4], row[-1][6], row[-1][7])
        channels.append(dict(views=n, bridge_vectors=b["valid_bridges"], different_vectors=b["different"],
                             different_responses=sum(stopped(u) != stopped(v)
                                                     for u, v in zip(a["events"], b["events"], strict=True)),
                             entropy=b["entropy_nats"], embedding_width=b["width"],
                             dtype=b["dtype"], embedding_bytes=b["vector_bytes"], symbol_bytes=a["symbol_bytes"],
                             token=a["cost"], latent=b["cost"]))
    return dict(contrasts=outcomes, observed=channels)


def depth_contrast(reference, oracle, measured, length):
    need(reference["ids"] == oracle["ids"] == measured["ids"] and not measured["assisted"]
         and not reference["assisted"] and oracle["assisted"], "Unmatched depth")
    entries = [decode(r) for r in (reference, oracle, measured)]
    names = sorted({k[3] for k in entries[0]})
    out = {}
    for name in ["all"]+names:
        a, b, c = [select(v, name) for v in entries]
        row = measured["scores"][name]
        need(row["groups"] == len(c) and row[f"survived_{length}"] == row["original"],
             "Incorrect path survival")
        out[name] = dict(n=len(c), supplied=sum(metric(a).values()), oracle=sum(metric(b).values()),
                         learned=sum(metric(c).values()), gap=pair(a, c), propagation=pair(a, b),
                         calls=row["calls"], survival=[row[f"survived_{i}"] for i in range(1, length+1)],
                         first={k: n for k, n in row.items() if k.startswith("first_")},
                         flags={k: n for k, n in row.items() if k.startswith("flag_")},
                         endpoint=row["endpoint"], accidental=row["accidental"],
                         revisit=row["revisit"], cycle=row["cycle"])
    return out
