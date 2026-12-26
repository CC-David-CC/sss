"""Audit the frozen four-call experiment and its linked one-call measurements."""

import argparse
import json
from itertools import product
from pathlib import Path
from time import perf_counter

from sss.records import file_sha256
from sss.suites.ascii_school import reader_relay as relay
from sss.suites.ascii_school.reader_fanout import N, READERS, VIEWS, WIRES, assess, interval
from .audit_structured_replication import require
from .reader_relay import audit as audit_relay

PARENT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired/relay.json"
POSITIVE = ("repeat", "packet_route")
FAILED = tuple(k for k in READERS if k not in POSITIVE)


def reduce(root):
    start = perf_counter()
    old = json.loads(PARENT.read_bytes())
    audit_relay(old)
    bank = relay.items(relay.fresh())
    readers = {}
    for r in old["readers"]:
        name = r["name"]
        raw = json.loads((root/f"{name}.json").read_bytes())
        cache = raw.pop("private_cache")
        require(raw == r and len(cache) == 4608, "Wrong frozen reader")
        readers[name] = dict(zip(bank, cache, strict=True))
    require(old["rows"] == relay.assess(bank, readers), "Failed prior replay")
    prepared = perf_counter()
    data = assess(bank, readers)
    data.update(parent=file_sha256(PARENT), verify_s=prepared-start, evaluation_s=perf_counter()-prepared)
    return data


def check(score, overlap):
    u, d, c = (score[k] for k in ("upstream", "downstream", "complete"))
    strict, counts = score["strict"], score["quartets"]
    require(0 <= u <= N and 0 <= d <= N and max(0, u+d-N) <= c <= min(u, d)
            and 0 <= strict <= c and strict <= score["all_outputs"] <= d
            and len(counts) == 12 and all(type(x) is int and 0 <= x <= 576 for x in counts)
            and sum(counts) == strict and set(score["edits"]) == set(VIEWS[1:]), "Bad census")
    for k, edits in score["edits"].items():
        require(len(edits) == 2, "Wrong number of readers")
        for j, r in enumerate(edits):
            causal = k == VIEWS[j+1] or (overlap and k in VIEWS[1:3])
            n = N-r["invalid"]
            expected = n-r["flips"] if causal else r["flips"]
            require(0 <= r["flips"] <= n <= N and r["wrong_change"] == expected
                    and score["all_outputs"] <= r["both"] <= n-expected, "Impossible pair")


def audit(data):
    require(data["parent"] == file_sha256(PARENT) and min(data["verify_s"], data["evaluation_s"]) > 0,
            "Unmatched relay")
    controls = data["controls"]
    require(set(controls) == {"solver", "independent", "constant", "inverted", "identity"}, "Controls")
    for name, s in controls.items():
        check(s, name != "independent")
        require(s["strict"] == N if name in ("solver", "independent") else s["strict"]*20 <= N,
                "Control failure")
    rows, upstream = {}, {}
    for key, r in zip(product(READERS, repeat=2), data["rows"], strict=True):
        a, b = key
        require((r["source"], r["receiver"]) == key and set(r["wires"]) == set(WIRES), "Missing cell")
        for wire, record in r["wires"].items():
            issued, valid, same = (record[k] for k in ("issued", "valid", "coincident"))
            require(0 <= valid <= issued <= N*8 and 0 <= same <= 2*issued
                    and (wire != "overlap" or same == 2*issued)
                    and (wire != "inverted" or same == 0), "Wrong routing")
            p = record["overlap"]
            check(p, True)
            require(p["all_outputs"]*8 <= valid and upstream.setdefault(a, p["upstream"]) == p["upstream"],
                    "Wrong source or downstream count")
            other = record["independent"]
            if wire in WIRES[:2]:
                check(other, False)
                require(other["upstream"] == p["upstream"], "Changed source")
            else:
                require(other is None, "Unregistered comparison")
        rows[key] = r["wires"]
    return rows


def contrasts(rows):
    result = {}
    for a, b in product(POSITIVE, repeat=2):
        wires = rows[a, b]
        base = wires["overlap"]["overlap"]["quartets"]
        refs = {k: v["overlap"] for k, v in wires.items() if k != "overlap"}
        refs["same"] = rows[a, a]["overlap"]["overlap"]
        for failed in FAILED:
            refs["source_"+failed] = rows[failed, b]["overlap"]["overlap"]
            refs["receiver_"+failed] = rows[a, failed]["overlap"]["overlap"]
        effects = {k: interval(base, v["quartets"]) for k, v in refs.items()}
        ok = 10*sum(base) >= 9*N and effects["same"]["delta"]*20 >= -N and all(
            v["delta"]*20 >= N for k, v in effects.items() if k not in ("same", "permuted"))
        result[a, b] = dict(passed=ok, effects=effects)
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    if a.source:
        data = reduce(a.source)
        audit(data)
        with a.path.open("x") as f:
            print(json.dumps(data, separators=(",", ":"), allow_nan=False), file=f)
    rows = audit(json.loads(a.path.read_bytes()))
    print(file_sha256(a.path))
    for key, row in rows.items():
        print(*key, [row[k]["overlap"]["strict"] for k in WIRES])
    for key, effect in contrasts(rows).items():
        print(*key, effect)


if __name__ == "__main__":
    main()
