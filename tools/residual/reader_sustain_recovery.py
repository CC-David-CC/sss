"""Which strict answers came back after a miss 128 updates into withdrawal?"""

import argparse
from itertools import product
import json

from .reader_sustain_timeline import (
    ARMS, CUT, METRICS, N, OFFSETS, ROOT, SEEDS, SPLITS, csv_bytes, index, require, sparse, tables,
)

INTERFACES = {"external": "strict", "native": "BA_strict"}


def partition(counts):
    """Only a pass at both last readings counts as a late pair."""
    sparse(counts)
    require(OFFSETS[-4:] == (3200, 3584, 4608, 6144) and CUT == 3072, "Unexpected schedule")
    deadline = OFFSETS.index(CUT + 128)
    switch = OFFSETS.index(CUT)
    bins = dict(at_start=0, at_3200=0, seen_then_missing=0, never_by_3200=0,
                lost_from_3072=0, late_pair=0, continuous=0, steady_since_3200=0,
                gap_3584=0, recovered=0, new=0, recovered_from_3072=0, last_only=0)
    for code, n in counts:
        marks = [bool(code & (1 << k)) for k in range(len(OFFSETS))]
        seen = any(marks[:deadline])
        lost = marks[switch] and not marks[deadline]
        bins["at_start"] += n * marks[0]
        bins["at_3200"] += n * marks[deadline]
        bins["lost_from_3072"] += n * lost
        if not marks[deadline]:
            bins["seen_then_missing" if seen else "never_by_3200"] += n
        bins["last_only"] += n * (marks[-1] and not marks[-2])
        if not all(marks[-2:]):
            continue
        bins["late_pair"] += n
        bins["recovered_from_3072"] += n * lost
        if not marks[deadline]:
            category = "recovered" if seen else "new"
        elif not marks[-3]:
            category = "gap_3584"
        elif all(marks):
            category = "continuous"
        else:
            category = "steady_since_3200"
        bins[category] += n
    require(sum(bins[k] for k in ("at_3200", "seen_then_missing", "never_by_3200")) == N,
            "Incomplete reference")
    require(sum(bins[k] for k in ("continuous", "steady_since_3200", "gap_3584", "recovered", "new"))
            == bins["late_pair"], "Incomplete late pair")
    return bins


def report(reports):
    base = tables(reports)
    scores = {(r["seed"], r["panel"], r["arm"], r["offset"]): r for r in base["series"]}
    late = index(base["late"], "seed panel arm interface", product(SEEDS, SPLITS, ARMS, INTERFACES))
    rows = []
    for seed in SEEDS:
        bins = index(reports[seed]["histories"], "panel arm metric", product(SPLITS, ARMS, METRICS))
        for panel, arm, interface in product(SPLITS, ARMS, INTERFACES):
            metric = INTERFACES[interface]
            parts = partition(bins[panel, arm, metric]["counts"])
            rule = late[seed, panel, arm, interface]
            require(parts["late_pair"] == rule["shared"] and
                    parts["late_pair"] + parts["last_only"] == rule["at_6144"] and
                    parts["at_3200"] == scores[seed, panel, arm, 3200][metric] and
                    parts["at_start"] == scores[seed, panel, arm, 0][metric], "Clock mismatch")
            rows.append(dict(seed=seed, panel=panel, arm=arm, interface=interface, n=N,
                             room_to_beat_high=N-rule["early_high"], **parts))
    return rows


def study(root=ROOT):
    from .reader_sustain import verify
    data = {s: verify(json.loads((root/f"sustain-{s}.json").read_bytes()), root=root) for s in SEEDS}
    return report(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Create the table once. Otherwise check bytes.")
    args = parser.parse_args()
    path = ROOT/"sustain-recovery.csv"
    body = csv_bytes(study())
    if args.write:
        with path.open("xb") as stream:
            stream.write(body)
    require(path.read_bytes() == body, "Different "+path.name)
    print(path.name, body.count(b"\n")-1)
