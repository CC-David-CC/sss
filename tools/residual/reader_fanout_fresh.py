"""Bind independent content to relay identities, then reproduce the fan-out grid."""

import argparse
import json
from math import isfinite
from pathlib import Path
from time import perf_counter

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_chain import reference
from sss.suites.ascii_school.reader_fanout import READERS, assess
from sss.suites.ascii_school.reader_fanout_fresh import PANEL, panel
from sss.suites.ascii_school.reader_relay import items
from .audit_structured_replication import require
from .reader_fanout import PARENT, audit as grid, contrasts
from .reader_relay import audit as relay

FIRST = PARENT.with_name("fanout.json")


def exact(cache, bank):
    oracle = reference(bank)
    result = {}
    require(len(cache) == len(bank) == 4608 and all(
        x is None or type(x) is int and 0 <= x < 12 for x in cache.values()), "Bad one-call response")
    for shift, name in enumerate(("original", "recoded")):
        ids = [k for k in bank if k[1]//2 == shift]
        result[name] = dict(exact=sum(cache[k] == oracle[k] for k in ids),
                            malformed=sum(cache[k] is None for k in ids))
    return result


def source(root, name, bank):
    path = root/f"{name}.json"
    require(path.stat().st_size <= 3_000_000, "Oversize cache")
    record = json.loads(path.read_bytes())
    raw = record.pop("private_cache")
    cache = dict(zip(bank, raw, strict=True))
    counts = exact(cache, bank)
    require(record["responses"] == digest(raw) and all(
        record["calls"][k][m] == v for k, d in counts.items() for m, v in d.items()), "Cache mismatch")
    return record, cache


def audit(data):
    old = json.loads(PARENT.read_bytes())
    relay(old)
    require(set(data) == {"first", "readers", "grid", "original_counts"} and data["first"] == file_sha256(FIRST)
            and set(data["original_counts"]) == set(READERS), "Wrong comparison")
    require(PANEL == digest([v.tokens() for v in items(panel()).values()]), "Wrong fresh panel")
    for r, ref in zip(data["readers"], old["readers"], strict=True):
        require(set(r) == (set(ref)-{"relay"}) | {"content", "responses"}
                and all(r[k] == ref[k] for k in ("name", "seed", "cell", "mode", "panel", "endpoint",
                                                 "model", "torch", "device", "batch", "practice_stream"))
                and r["content"] == PANEL != ref["relay"] and len(bytes.fromhex(r["responses"])) == 32
                and set(r["calls"]) == set(r["seconds"]) == {"original", "recoded"}
                and min(r["seconds"].values()) > 0 and sum(r["seconds"].values()) <= r["probe_s"]
                and 0 < r["prepare_s"] < r["total_s"] <= 1800 and r["probe_s"] <= r["total_s"],
                "Different reader or settings")
        prior = data["original_counts"][r["name"]]
        require(set(prior) == set(r["calls"]), "Missing prior counts")
        for k, c in r["calls"].items():
            require(c["calls"] == 2304 and len(c["stages"]) == 4
                    and min(c["invalid"], c["missing_stop"]) >= 0
                    and max(c["invalid"], c["missing_stop"]) <= c["malformed"] <= c["invalid"]+c["missing_stop"]
                    and c["malformed"] <= 2304 and all(isfinite(s["margin"]) and all(
                        0 <= s[v] <= 2304 for v in ("symbol", "helper", "native")) for s in c["stages"]),
                    "Wrong call census")
            for value, proof in ((c, c), (prior[k], ref["calls"][k])):
                top = proof["stages"][-1]["symbol"]
                require(value["malformed"] == proof["malformed"] and
                        max(0, top-proof["missing_stop"]) <= value["exact"] <= min(top, 2304-proof["malformed"]),
                        "Impossible symbol and stop count")
    return grid(data["grid"])


def reduce(root, earlier):
    start = perf_counter()
    bank = items(panel())
    caches, readers = {}, []
    for name in READERS:
        r, caches[name] = source(root, name, bank)
        readers.append(r)
    from sss.suites.ascii_school.reader_relay import fresh, assess as original
    old = json.loads(PARENT.read_bytes())
    earlier_bank = items(fresh())
    earlier_cache, prior = {}, {}
    for ref in old["readers"]:
        name = ref["name"]
        raw = json.loads((earlier/f"{name}.json").read_bytes())
        earlier_cache[name] = dict(zip(earlier_bank, raw.pop("private_cache"), strict=True))
        require(raw == ref, "Earlier cache metadata")
        prior[name] = exact(earlier_cache[name], earlier_bank)
    require(original(earlier_bank, earlier_cache) == old["rows"], "Earlier cache drift")
    ready = perf_counter()
    new = assess(bank, caches)
    new.update(parent=file_sha256(PARENT), verify_s=ready-start, evaluation_s=perf_counter()-ready)
    return dict(first=file_sha256(FIRST), readers=readers, original_counts=prior, grid=new)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--earlier", type=Path)
    a = p.parse_args()
    if a.source or a.earlier:
        if not (a.source and a.earlier):
            p.error("Provide both caches")
        data = reduce(a.source, a.earlier)
        audit(data)
        with a.path.open("x") as f:
            print(json.dumps(data, separators=(",", ":"), allow_nan=False), file=f)
    rows = audit(json.loads(a.path.read_bytes()))
    print(file_sha256(a.path))
    first = grid(json.loads(FIRST.read_bytes()))
    for pair, wires in rows.items():
        n = wires["overlap"]["overlap"]["strict"]
        print(*pair, n, n-first[pair]["overlap"]["overlap"]["strict"])
    for pair, d in contrasts(rows).items():
        print(*pair, d["passed"], d["effects"]["same"])


if __name__ == "__main__":
    main()
