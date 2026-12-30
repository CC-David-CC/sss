"""Supplementary counts of the same groups across four saved interleaved readings."""

import argparse
import csv
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import sys

STEPS = (36864, 49152, 61440, 73728)
READERS = tuple(product((7612, 7613, 7614), ("packet", "sequence")))
SLICES = tuple(product(("fresh", "validation"), ("omitted", "familiar"),
                       ("native", "26_free", "30_free")))
BINS = tuple(f"pass_{k:04b}" for k in range(16))


def require(test, why):
    if not test:
        raise ValueError(why)


def histogram(columns, n):
    """Each observation is one complete group on one start, ordered earliest first."""
    require(len(columns) == 4 and n > 0 and all(len(c) == n for c in columns), "Missing group")
    bins = [0] * 16
    for states in zip(*columns, strict=True):
        require(all(type(s) is int and s in (0, 1) for s in states), "Nonbinary result")
        a, b, c, d = states
        bins[8*a + 4*b + 2*c + d] += 1
    return bins


def summarize(bins, n):
    """Report intersections separately from gains and from endpoint-only recovery."""
    require(len(bins) == 16 and all(type(x) is int and x >= 0 for x in bins)
            and sum(bins) == n, "Invalid history counts")

    def passing(bits):
        return sum(count for i, count in enumerate(bins) if i & bits == bits)

    return dict(n=n, before=passing(8), anchor=passing(4), middle=passing(2), end=passing(1),
                prior_kept=passing(12), first_kept=passing(6), last_kept=passing(3),
                anchor_new=sum(bins[4:8]), new_through_middle=bins[6]+bins[7],
                new_through_end=bins[7], all_three=passing(7),
                lost_then_back=bins[5]+bins[13], all_four=passing(15))


def cell(row, panel, family, method):
    q = row["scores"][panel]
    if method == "native":
        return q["native"]["cells"][family]
    return q["reuse"][method[:2]]["free"][family]


def endpoint(folder, step):
    """Verify a saved CPU-readable probe without opening any weights."""
    meta = json.loads((folder/"run.json").read_bytes())
    design = meta["design"]
    require(design["schedule"] == "interleaved" and design["start"] == step-12288
            and design["steps"] == list(range(step-9216, step+1, 3072))
            and design["mini"] is False and design["parameters"] == 30451712
            and design["omitted"] == [1, 0] and len(meta["row_digests"]) == 4,
            "Wrong study or checkpoint")
    with gzip.open(folder/f"step-{step}.json.gz", "rb") as stream:
        raw = stream.read(8_000_001)
    require(len(raw) <= 8_000_000, "Oversized probe")
    row = json.loads(raw)
    canonical = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                           allow_nan=False).encode()
    require(row["step"] == step and hashlib.sha256(canonical).hexdigest() == meta["row_digests"][-1],
            "Changed probe")
    return meta, row


def extract(folders):
    """Emit counts and checkpoint identities only, never membership vectors."""
    records = [endpoint(folder, step) for folder, step in zip(folders, STEPS, strict=True)]
    first = records[0][0]["design"]
    reader = first["seed"], first["arch"]
    require(reader in READERS, "Unknown reader")
    for (prev, row), (current, _) in zip(records[:-1], records[1:], strict=True):
        d = current["design"]
        require(all(d[k] == first[k] for k in ("seed", "arch", "panels", "initial", "composition",
                                                "practice", "fields", "device", "torch", "recompute"))
                and d["parent"] == prev["sha256"] and d["boundary"] == row["model"],
                "Changed reader, table order or parent")
    pins = [m["sha256"] for m, _ in records]
    require(len(set(pins)) == 4 and all(len(bytes.fromhex(pin)) == 32 for pin in pins),
            "Invalid checkpoints")
    counts = []
    for panel, family, method in SLICES:
        n = 576 if family == "omitted" else 1728
        columns = [cell(row, panel, family, method)["groups"] for _, row in records]
        counts.append(histogram(columns, n))
    return dict(seed=reader[0], arch=reader[1], checkpoints=pins, counts=counts)


def check_counts(bins, cells, n):
    """Compare the histogram to every published marginal and adjacent intersection."""
    s = summarize(bins, n)
    for part, key in zip(cells, ("before", "anchor", "middle", "end"), strict=True):
        require(part["membership"] == {"n": n, "strict": s[key]}, "Different marginal")
    for part, key in zip(cells[1:], ("prior_kept", "first_kept", "last_kept"), strict=True):
        require(part["change"]["retained"] == s[key], "Different adjacent overlap")
    return s


def rows(folder, histories):
    """Join private reductions to aggregate reports and the registered bounds."""
    from .reader_call_persistence import retained
    require([(h["seed"], h["arch"]) for h in histories] == list(READERS), "Wrong reader grid")
    for h in histories:
        seed, arch = h["seed"], h["arch"]
        require(set(h) == {"seed", "arch", "checkpoints", "counts"}, "Unexpected field")
        chain = hashlib.sha256("".join(h["checkpoints"]).encode("ascii")).hexdigest()
        readings = []
        for step, pin in zip(STEPS, h["checkpoints"], strict=True):
            p = folder/f"compare-{seed}-{arch}-interleaved-{step}.json"
            run = json.loads(p.read_bytes())
            d, row = run["design"], run["rows"][-1]
            require((d["seed"], d["arch"], d["schedule"], row["step"]) ==
                    (seed, arch, "interleaved", step) and run["sha256"] == pin, "Wrong report")
            readings.append(row)
        for (panel, family, method), bins in zip(SLICES, h["counts"], strict=True):
            parts = [cell(row, panel, family, method) for row in readings]
            s = check_counts(bins, parts, 576 if family == "omitted" else 1728)
            limits = retained(parts)
            for name, prefix in (("all_three", "all"), ("new_through_middle", "new_through_middle"),
                                 ("new_through_end", "new_through_end")):
                require(limits[prefix+"_min"] <= s[name] <= limits[prefix+"_max"],
                        "Outside registered bounds")
            yield dict(seed=seed, arch=arch, panel=panel, family=family, method=method,
                       chain=chain,
                       **s, **dict(zip(BINS, bins, strict=True)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--extract", type=Path, nargs=4, metavar="PRIVATE_FOLDER")
    mode.add_argument("--join", type=Path, nargs=6, metavar="COUNT_FILE")
    mode.add_argument("--check", type=Path, metavar="TABLE")
    args = parser.parse_args()
    if args.extract:
        print(json.dumps(extract(args.extract), separators=(",", ":")))
        return
    from .reader_substeps_fields import ROOT
    if args.join:
        histories = [json.loads(f.read_bytes()) for f in args.join]
    else:
        with args.check.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            data = list(reader)
            header = reader.fieldnames
        require(len(data) == len(READERS)*len(SLICES), "Missing or repeated history")
        histories = []
        for i, (seed, arch) in enumerate(READERS):
            paths = [ROOT/f"compare-{seed}-{arch}-interleaved-{step}.json" for step in STEPS]
            pins = [json.loads(p.read_bytes())["sha256"] for p in paths]
            segment = data[i*len(SLICES):(i+1)*len(SLICES)]
            counts = [[int(item[k]) for k in BINS] for item in segment]
            histories.append(dict(seed=seed, arch=arch, checkpoints=pins, counts=counts))
    table = list(rows(ROOT, histories))
    if args.check:
        require(header == list(table[0]) and data == [{k: str(v) for k, v in r.items()} for r in table],
                "Different table")
        print("Verified histories", len(table))
    else:
        out = csv.DictWriter(sys.stdout, fieldnames=table[0], lineterminator="\n")
        out.writeheader()
        out.writerows(table)


if __name__ == "__main__":
    main()
