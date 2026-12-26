"""Check every prompt-preserving prefix intervention against the frozen free reader."""

import argparse
import json
from math import comb, isclose
from pathlib import Path

from sss.records import file_sha256
from .audit_structured_replication import require
from .reader_binding import references
from .reader_exchange import EDITS, NUISANCE, RELEVANT, interval, pair, turnover


def decomposition(counts, edges, effects):
    require(len(counts) == 16 and len(edges) == 32 and len(effects) == 4, "Wrong grid")
    expected = {(m, m | (1 << j)) for m in range(16) for j in range(4) if not m & (1 << j)}
    require({(e["source"], e["target"]) for e in edges} == expected, "Missing change")
    result = [0.]*4
    for row in edges:
        a, b = row["source"], row["target"]
        turnover(dict(row, retained=counts[a]-row["lost"]), counts[a], counts[b])
        j = (a ^ b).bit_length()-1
        result[j] += (counts[b]-counts[a])/(4*comb(3, a.bit_count()))
    require(all(isclose(v, w, abs_tol=1e-8) for v, w in zip(result, effects))
            and isclose(sum(result), counts[-1]-counts[0], abs_tol=1e-8), "Changed contributions")


def check(data, ref):
    require(all(data[k] == ref[k] for k in ("seed", "cell", "mode", "endpoint", "model", "panel", "device",
                                            "torch", "batch", "free", "controls"))
            and 0 < data["probe_s"] <= data["total_s"] <= 2700, "Wrong reader or replay")
    first = data["free"]
    rows = data["readings"]
    counts = [r["joint"] for r in rows]
    require(counts[0] == 0 and counts[-1] == first["groups"]
            and sum(r["seconds"] for r in rows) < data["probe_s"], "Boundary mismatch")
    for m, r in zip(range(16), rows, strict=True):
        require(r["mask"] == m and set(r["edits"]) == set(EDITS) and r["seconds"] > 0, "Wrong window")
        hits = []
        for name, item in r["edits"].items():
            origin = first["edits"][name]
            pair(item, origin["both"], name in NUISANCE)
            hits.append(item["inherit"])
            if not m:
                require(item["flips"] == [0, 0] and item["retain"] == origin["both"], "No-op drift")
            if m == 15:
                require(item["inherit"] == origin["both"] and item["flips"] == [origin["flips"]]*2,
                        "Complete swap drift")
        require(max(0, sum(hits)-48*(len(hits)-1)) <= r["joint"] <= min(hits), "Impossible intersection")
    decomposition(counts, data["transitions"], data["contributions"])
    effects = data["primary"]
    require(set(effects) == {"6-2", "6-4", "3-12"}, "Missing primary test")
    for k, v in effects.items():
        a, b = map(int, k.split("-"))
        interval(v, counts[a]-counts[b])
    ok = first["groups"] >= 44 and all(first["edits"][k]["both"] >= 44 for k in RELEVANT)
    passes = ok and counts[6] >= 44 and all(effects[k]["delta"]*20 >= 48 and effects[k]["low"] > 0
                                            for k in ("6-2", "6-4"))
    good = [m for m, count in enumerate(counts[:-1]) if count >= 44]
    return dict(eligible=ok, passes=passes,
                smallest=[m for m in good if m.bit_count() == min(v.bit_count() for v in good)])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    refs = references()
    if a.source:
        records = []
        for ref in refs:
            path = a.source/'{seed}-{cell}-{mode}.json'.format(**ref)
            require(path.stat().st_size <= 4_000_000, "Oversize measurement")
            record = json.loads(path.read_bytes())
            check(record, ref)
            records.append(record)
        with a.path.open("x") as out:
            print(json.dumps(records, allow_nan=False, separators=(",", ":")), file=out)
    for r, ref in zip(json.loads(a.path.read_bytes()), refs, strict=True):
        print(r["seed"], r["cell"], r["mode"], check(r, ref), [s["joint"] for s in r["readings"]])
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
