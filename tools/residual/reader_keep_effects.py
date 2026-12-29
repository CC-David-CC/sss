"""What survives if the same reader continues its last reminder instead?"""

from collections import Counter
from itertools import product

from sss.suites.ascii_school.reader_key_rank import require
from .reader_rehearse_timeline import CUT, END, N, SEEDS, SPLITS, TIMES
from .reader_signal_contrasts import direction

AFTER = tuple(t-CUT for t in TIMES if t >= CUT)
FORK = TIMES.index(CUT)
LENGTH = len(AFTER)
MASK = (1 << LENGTH)-1
CHECKS = (128, 1536, 3072)
INTERFACES = {"native": ("BA", "BA_strict"), "external": ("path", "strict")}
ACTIVE = ("target", "swap")


def sparse(entries, bits):
    """Every occupied pattern occurs exactly once, with a positive integer weight."""
    require(type(entries) is list and 0 < len(entries) <= N, "Missing histogram")
    counts = {}
    prev = -1
    for item in entries:
        require(type(item) is list and len(item) == 2, "Malformed history")
        code, n = item
        require(type(code) is type(n) is int and prev < code < 1 << bits and 0 < n <= N,
                "Invalid or duplicated pattern")
        counts[code] = n
        prev = code
    require(sum(counts.values()) == N, "Missing starts")
    return counts


def checked(counts, prior, sham):
    """Match the entire Discard path of each histogram to the original withdrawal."""
    require(AFTER == (0, 1, 8, 16, 32, 128, 512, 1536, 3072)
            and CUT == 24576 and END == 27648 and FORK == 15, "Changed schedule")
    old = Counter()
    for mask, n in sparse(prior, len(TIMES)).items():
        old[mask >> FORK] += n
    present = Counter()
    pairs = []
    for mask, n in sparse(counts, 2*LENGTH).items():
        off, on = mask & MASK, mask >> LENGTH
        require(off & 1 == on & 1, "Unpaired initial answers")
        require(not sham or off == on, "Changed Sham answer")
        present[off] += n
        pairs.append((off, on, n))
    require(present == old, "Different withdrawal histories")
    return pairs


def cells(total, discard, keep, shared):
    require(0 <= shared <= min(discard, keep) and discard+keep-shared <= total <= N,
            "Impossible paired effect")
    return dict(n=total, discard=discard, keep=keep, both=shared, keep_only=keep-shared,
                discard_only=discard-shared, neither=total-discard-keep+shared, net=keep-discard)


def paired(counts, prior, sham=False):
    """Compare the same starts under both treatments without reading per-item flags."""
    data = checked(counts, prior, sham)
    for i, elapsed in enumerate(AFTER):
        bit = 1 << i
        prefix = bit*2-1

        def compare(anchor, need):
            bins = [0, 0, 0, 0]
            for off, on, n in data:
                if anchor is None or off & 1 == anchor:
                    bins[(off & need == need) + 2*(on & need == need)] += n
            neither, left, right, both = bins
            return cells(sum(bins), left+both, right+both, both)

        all_starts = compare(None, bit)
        passed = compare(1, bit)
        missed = compare(0, bit)
        continuous = compare(1, prefix)
        require(all(all_starts[k] == passed[k]+missed[k] for k in all_starts),
                "Inconsistent split at the boundary")
        yield elapsed, dict(current=all_starts, passed=passed, missed=missed, continuous=continuous)


def decisions(effects):
    """Signs for all seeds, both panels, and every required member of a decision."""
    out = []
    for arm, interface in product(ACTIVE, INTERFACES):
        original, strict = INTERFACES[interface]
        keys = list(product(SEEDS, SPLITS))

        def lookup(seed, panel, metric, time, group):
            return effects[seed, arm, panel, metric, time, group]

        for group, times in (("continuous", (AFTER[-1],)), ("current", CHECKS)):
            need = list(product((original, strict), times))

            def block(seed, panel):
                return [lookup(seed, panel, m, t, group) for m, t in need]

            panels = [block(*k) for k in keys]
            zero = sum(any(r["n"] == 0 for r in v) for v in panels)
            low = direction([min(r["net"] for r in v) for v in panels])
            high = direction([max(r["net"] for r in v) for v in panels])
            result = "benefit" if low["low"] > 0 else "cost" if high["high"] < 0 else "no_common_sign"
            if group == "continuous" and zero:
                result = "empty_baseline"
            out.append(dict(arm=arm, interface=interface, decision=group,
                            pairs=len(keys), checks_per_pair=len(need), no_opportunity=zero,
                            all_positive=low["up"], all_negative=high["down"],
                            min_net=low["low"], max_net=high["high"], result=result))
    return out
