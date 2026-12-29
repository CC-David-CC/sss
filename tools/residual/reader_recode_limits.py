"""What could the reverse field pair already do, given only original BA counts?"""

import argparse
from itertools import product

from sss.suites.ascii_school.reader_compose import KEYS, functions
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_switch_early import subset
from sss.suites.ascii_school.structured_teaching import PAYLOAD
from .reader_rehearse_timeline import ARMS, N, ROOT, SEEDS, SPLITS, START, TIMES, load
from .reader_substeps_lag_loss import csv_bytes

SIZES = dict(limits=432, crossover=144)


def permutation(pairs):
    """Every correct first call visits a different second input on the original census."""
    require(len(pairs) == 8 and KEYS == tuple(range(12)) and PAYLOAD == 14, "Changed field types")
    seen = set()
    for pair in pairs:
        table, reverse = pair
        a, b = functions(table)
        require(functions(reverse) == (a, b) and table != reverse and table not in seen
                and tuple(sorted(b)) == KEYS, "Not a matched permutation")
        seen.add(table)
    require(len(seen)*len(KEYS) == N == 96, "Different original census")


def bounds(left, right, n=N):
    """Bounds for correct stopped calls at both steps. The sets need not be independent."""
    require(type(n) is int and n > 0 and all(type(x) is int and 0 <= x <= n for x in (left, right)),
            "Invalid call total")
    return max(0, left+right-n), min(left, right)


def counts(panel):
    """K and V always refer to the field prompt, never the operation tag."""
    result = dict(n=N)
    for op, field in product("ba", "kv"):
        p = panel["operations"][op.upper()]
        r = p["self"]["full"] if field == "k" else p["value"]
        symbol = r["correct" if field == "k" else "symbol"]
        legal, stopped, exact = r["in_range"], r["stop"], r["exact"]
        lo, hi = bounds(symbol, stopped)
        require(type(exact) is type(legal) is int and lo <= exact <= hi and symbol <= legal <= N,
                "Incompatible field counts")
        name = op+field
        result.update({name: exact, name+"_outside": N-legal, name+"_wrong": legal-symbol,
                       name+"_unstopped": symbol-exact})
    paths = panel["programs"]["BA"]["arms"]
    require(paths["true"]["both"] == result["av"], "Different complete second census")
    for mode, field in (("self_full", "k"), ("value", "v")):
        left = result["b"+field]
        lo, hi = bounds(left, result["av"])
        row = paths[mode]
        require(row["n"] == N and row["first"] == left and type(row["both"]) is int
                and lo <= row["both"] <= hi, "Inconsistent measured path")
        result[field+"v"] = row["both"]
        low, high = bounds(left, result["ak"])
        result[field+"k_min"] = low
        result[field+"k_max"] = high
    result["kv_minus_vk_min"] = result["kv"]-result["vk_max"]
    result["kv_minus_vk_max"] = result["kv"]-result["vk_min"]
    return result


def contrast(target, swap):
    """Require an advantage in each direction separately, then show the signed interaction."""
    a, b = target["kv_minus_vk_min"], target["kv_minus_vk_max"]
    c, d = -swap["kv_minus_vk_max"], -swap["kv_minus_vk_min"]
    return dict(target_min=a, target_max=b, swap_min=c, swap_max=d,
                interaction_min=a+c, interaction_max=b+d,
                forced=int(a > 0 and c > 0), possible=int(b > 0 and d > 0))


def tables(reports):
    require(set(reports) == set(SEEDS), "Incomplete readers")
    detail, signed = [], []
    for seed in SEEDS:
        src = reports[seed]
        require(src["seed"] == seed and set(src["arms"]) == set(ARMS), "Wrong comparison")
        by_arm = {k: src["arms"][k]["rows"] for k in ARMS}
        require(all(len(v) == len(TIMES) for v in by_arm.values()), "Missing observation")
        for (j, t), split in product(enumerate(TIMES), SPLITS):
            header = dict(seed=seed, panel=split, offset=t, step=START+t)
            grid = {}
            for arm, rows in by_arm.items():
                r = rows[j]
                require((r["offset"], r["step"]) == (t, START+t), "Different clock")
                grid[arm] = counts(r["scores"][split])
                detail.append(dict(header, arm=arm, **grid[arm]))
            signed.append(dict(header, **contrast(grid["target"], grid["swap"])))
    return dict(limits=detail, crossover=signed)


def emit(results, write=False, root=ROOT):
    require({k: len(v) for k, v in results.items()} == SIZES, "Incomplete limits")
    outputs = {root/f"recode-{k}.csv": csv_bytes(v) for k, v in results.items()}
    if write:
        require(all(not p.exists() and not p.is_symlink() for p in outputs), "Existing output")
    for p, data in outputs.items():
        if write:
            with p.open("xb") as f:
                f.write(data)
        require(not p.is_symlink() and data == p.read_bytes(), f"Changed {p.name}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    for pairs in subset(panels()).values():
        permutation(pairs)
    emit(tables(load()), args.write)
    print("Checked", SIZES)
