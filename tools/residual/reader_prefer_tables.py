"""Same-start gains, matched rotations and cross-panel decisions for PREFER."""

from itertools import product

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_sustain import ARMS, SEEDS, SPLITS
from .reader_key_verify import fields
from .reader_prefer import BITS, FIELDS, N, NAMES, POLICIES, SHIFTS
from .reader_prefer_checks import paired, verify_program

STEPS = (73728, 76800)
METRICS = ("exact", "strict")
REFERENCES = tuple(k for k in BITS if k != "prefer")
DOMAIN = tuple(product(SEEDS, ARMS, SPLITS, STEPS))
SIZES = dict(readings=720, choices=144, pairs=1440, rotations=5184,
             controls=576, decisions=36, gates=6, snapshots=3)


def choice_counts(rows):
    """Separate ties and agreement from cases where exactly one answer is correct."""
    def count(test):
        return sum(n for vote, hit, same, n in rows if test(vote, hit, same))
    return dict(
        n=N, stay=count(lambda v, h, s: v < 0), tie=count(lambda v, h, s: v == 0),
        exchange=count(lambda v, h, s: v > 0), identical=count(lambda v, h, s: s),
        same_wrong=count(lambda v, h, s: s and not h),
        different_wrong=count(lambda v, h, s: not s and not h),
        both=count(lambda v, h, s: h == 3), direct_only=count(lambda v, h, s: h == 1),
        global_only=count(lambda v, h, s: h == 2),
        choose_right=count(lambda v, h, s: (v, h) in ((-1, 1), (1, 2))),
        choose_wrong=count(lambda v, h, s: (v, h) in ((-1, 2), (1, 1))),
        tied_right=count(lambda v, h, s: v == 0 and h == 1),
        tied_wrong=count(lambda v, h, s: v == 0 and h == 2),
    )


def contrast(current, reference, shared):
    return dict(n=N, prefer=current, other=reference, both=shared, gained=current-shared,
                lost=reference-shared, neither=N-current-reference+shared, gap=current-reference)


def benchmark(values, preferred, bound):
    """Keep the difference from the rotation mean as an exact numerator over count."""
    count, top, numerator = len(values), max(values), sum(values)
    return dict(n=N, prefer=preferred, oracle=bound, headroom=bound-preferred,
                count=count, sum_scores=numerator, gap_sum=count*preferred-numerator,
                strongest=top, top_gap=preferred-top,
                better=sum(preferred > x for x in values), tied=values.count(preferred),
                worse=sum(preferred < x for x in values))


def group_tables(out, base, name, group):
    verify_program(name, group)
    header = dict(base, program=name)
    for p in POLICIES:
        values = {k: group["scores"][p][k] for k in FIELDS}
        out["readings"].append(dict(header, policy=p, n=N, **values))
    votes = choice_counts(group["choices"])
    require(sum(votes[k] for k in ("choose_right", "choose_wrong", "tied_right", "tied_wrong"))
            == votes["direct_only"]+votes["global_only"], "Different disagreement counts")
    out["choices"].append(dict(header, **votes))
    gaps, top = {}, {}
    for j, k in enumerate(METRICS):
        for ref in REFERENCES:
            result = contrast(*paired(group, k, "prefer", ref))
            gaps[k, ref] = result
            out["pairs"].append(dict(header, metric=k, reference=ref, **result))
        ceiling = gaps[k, "oracle"]
        for axis in SHIFTS:
            seen = []
            for d, row in enumerate(group["rotated"][axis], start=1):
                seen.append(row[j])
                result = contrast(ceiling["prefer"], row[j], row[j+2])
                out["rotations"].append(dict(header, metric=k, axis=axis, shift=d, **result))
            comparison = benchmark(seen, ceiling["prefer"], ceiling["other"])
            top[k, axis] = comparison["top_gap"]
            out["controls"].append(dict(header, metric=k, axis=axis, **comparison))
    return gaps, top


def observation(out, key, panel):
    fields(panel, NAMES)
    seed, arm, split, step = key
    base = dict(seed=seed, arm=arm, panel=split, step=step)
    data = {op: group_tables(out, base, op, panel[op]) for op in NAMES}
    gaps, top = data["BA"]
    signs = {}
    for ref in ("direct", "reverse"):
        signs[ref] = int(all(gaps[k, ref]["gap"] > 0 for k in METRICS))
    for axis in SHIFTS:
        signs[axis] = int(all(top[k, axis] > 0 for k in METRICS))
    cost = {}
    for k in METRICS:
        changes = [d[k, "direct"] for op, (d, _) in data.items() if op != "BA"]
        cost[k+"_lower"] = sum(c["gap"] < 0 for c in changes)
        for event in ("gained", "lost"):
            cost[k+"_"+event] = sum(c[event] for c in changes)
    out["decisions"].append(dict(base, **signs, improvement=signs["direct"]*signs["reverse"],
                                 specific=signs["table"]*signs["key"],
                                 familiar_harm=int(bool(cost["exact_lower"] or cost["strict_lower"])),
                                 **cost))


def decisions(out):
    for arm in ARMS:
        both = []
        for step in STEPS:
            rows = [r for r in out["decisions"] if (r["arm"], r["step"]) == (arm, step)]
            require(len(rows) == 6, "Missing seed or panel")
            counts = {k: sum(r[k] for r in rows) for k in
                      ("direct", "reverse", "table", "key", "improvement", "specific", "familiar_harm")}
            flags = dict(improved_all=int(counts["improvement"] == 6),
                         specific_all=int(counts["specific"] == 6),
                         any_harm=int(counts["familiar_harm"] > 0))
            both.append(flags)
            out["gates"].append(dict(arm=arm, step=step, comparisons=6, **counts, **flags))
        out["snapshots"].append(dict(
            arm=arm, improved_both=int(all(r["improved_all"] for r in both)),
            specific_both=int(all(r["specific_all"] for r in both)),
            harm_both=int(all(r["any_harm"] for r in both)),
            harm_either=int(any(r["any_harm"] for r in both)),
        ))


def tables(cells):
    """Input is a complete collection of already verified panel records."""
    require(set(cells) == set(DOMAIN) and len(cells) == len(DOMAIN) == 36, "Incomplete schedule")
    require(all(type(s) is type(t) is int for s, _, _, t in cells), "Invalid seed or step")
    out = {k: [] for k in SIZES}
    for key in DOMAIN:
        observation(out, key, cells[key])
    decisions(out)
    require({k: len(v) for k, v in out.items()} == SIZES, "Incomplete summaries")
    return out
