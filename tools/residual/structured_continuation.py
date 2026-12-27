"""Verify both private resumes and publish only paired development totals."""

import argparse
from functools import lru_cache
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import canonical, file_sha256
from .audit_structured_delayed import check_row, compact, milestones, read, require
from .structured_extension import BASE, STEPS as OLD, verify as previous
from .structured_postfit import contrast

PRIOR = BASE.with_name("extended.json")
PIN = "0bdd3aad7e39913e19e71c27b82d8fdeaaab9f94b73207a0bf23a0460d369595"
STEPS = tuple(range(104448, 147457, 6144))


@lru_cache(maxsize=64)
def _order_prefix(epochs):
    """Keep only the deterministic shuffle state and open JSON array hash.

    Each 49,152-update block adds 512 epochs. Never cache evidence from
    files or validated runs. Copy the hash before extending a prefix.
    """
    rng = Random(7310)
    start = (epochs-1)//512*512 if epochs else 0
    if start:
        state, prefix = _order_prefix(start)
        rng.setstate(state)
        checksum = prefix.copy()
    else:
        checksum = sha256(b"[")
    for epoch in range(start, epochs):
        if epoch:
            checksum.update(b",")
        checksum.update(canonical(rng.sample(range(768), 768))[1:-1])
    return rng.getstate(), checksum


def order(end=STEPS[-1]):
    _, prefix = _order_prefix(max(0, end//96))
    checksum = prefix.copy()
    checksum.update(b"]")
    return checksum.hexdigest()


def parents():
    require(file_sha256(PRIOR) == PIN, "Changed first extension")
    return previous(json.loads(PRIOR.read_bytes()))["runs"]


def present(row, field):
    bits = row[field]
    require(len(bits) == 48 and all(type(x) is int and x in (0, 1) for x in bits),
            "Invalid development outcomes")
    return bits


def paired(before, after):
    a, b = [present(r, "groups") for r in (before, after)]
    return [x*y for x, y in zip(a, b, strict=True)]


def history(path, prior):
    schedule = tuple(prior["schedule"])
    header, original = read(path)
    require(header == {k: v for k, v in prior.items() if k not in ("rows", "receipt", "milestones")}
            and tuple(r["step"] for r in original) == schedule, "Wrong source history")
    for i, (r, public) in enumerate(zip(original, prior["rows"][-len(schedule):], strict=True)):
        present(r, "correct")
        present(r, "groups")
        if not i and schedule[0] != 0:
            # Only the preceding segment has the masks needed for this first transition.
            public = {k: v for k, v in public.items() if k not in ("exact_change", "groups_change")}
        require(compact(r, original[i-1] if i else None) == public, "Source observation changed")
    return original[-1]


def reduce_one(source, earlier, prior, steps=STEPS):
    name = prior["branch"]
    last = history(earlier/"results"/f"{name}.jsonl", prior)
    path = source/"results"/f"{name}.jsonl"
    info, raw = read(path)
    require(tuple(r["step"] for r in raw) == steps, "Incomplete resume")
    receipt = json.loads(path.with_suffix(".receipt.json").read_bytes())
    checksum, size, seconds = (source/f"{name}.archive").read_text().split()
    require((checksum, int(size)) == (receipt["sha256"], receipt["size"]), "Archive mismatch")
    receipt["archive_s"] = float(seconds)
    rows = []
    for item in raw:
        present(item, "correct")
        present(item, "groups")
        rows.append(compact(item, last))
        last = item
    return dict(info, rows=rows, milestones=milestones(prior["rows"]+rows), receipt=receipt), paired(*raw[-2:])


def validate(run, prior, expected, pin=PIN, steps=STEPS):
    rows, seal, proof = run["rows"], run["receipt"], run["split"]
    start = prior["rows"][-1]
    require(run["parent"] == pin and run["model"] == start["model"]
            and run["checkpoint"] == prior["receipt"]["sha256"]
            and all(run[k] == prior[k] for k in ("seed", "branch", "torch"))
            and run["order"] == expected and tuple(run["schedule"]) == steps
            and tuple(r["step"] for r in rows) == steps and run["train_tokens"] == 39321600,
            "Resume lineage changed")
    require((proof["split"], proof["step"]) == (1, 2) and len(bytes.fromhex(proof["model"])) == 32
            and proof["model"] != run["model"], "Bad split")
    require(seal["cursor"] == steps[-1] and seal["model"] == rows[-1]["model"]
            and len(bytes.fromhex(seal["sha256"])) == 32 and seal["sha256"] != run["checkpoint"]
            and 365000000 < seal["size"] < 400000000, "Wrong endpoint")
    startup = [run[k] for k in ("restore_s", "check_s", "split_s")]
    require(all(isfinite(t) and t > 0 for t in startup+[seal[k] for k in
            ("archive_s", "prepare_s", "write_s")]), "Invalid verification cost")
    # Timers restart at the resume. Turnover still refers to the previous endpoint.
    old = dict(start, train_s=0., elapsed=sum(startup))
    for row in rows:
        check_row(row, old, run["branch"])
        require(isfinite(row["elapsed"]) and row["elapsed"]-old["elapsed"] >= row["train_s"]-old["train_s"],
                "Inconsistent probe timings")
        old = row
    require(run["milestones"] == milestones(prior["rows"]+rows), "Changed milestone")


def next_steps(cursor):
    require(cursor in (OLD[-1], 147456, 196608, 245760, 294912, 344064, 393216, 442368, 491520,
                       540672, 589824, 638976, 688128, 737280, 786432,
                       835584, 884736, 933888, 983040),
            "Unregistered horizon")
    return tuple(range(cursor+6144, cursor+49153, 6144))


def verify(data, earlier=None, pin=PIN):
    runs, p = data["runs"], data["paired"]
    earlier = parents() if earlier is None else earlier
    steps = next_steps(earlier[0]["receipt"]["cursor"])
    expected = order(steps[-1])
    for run, prior in zip(runs, earlier, strict=True):
        validate(run, prior, expected, pin, steps)
    a, b = [r["rows"][-1]["groups_change"]["retained"] for r in runs]
    both, left, right, neither = [p[k] for k in ("both", "continue_only", "full_ft_only", "neither")]
    require(all(type(n) is int and n >= 0 for n in (both, left, right, neither))
            and both+left+right+neither == 48 and a == both+left and b == both+right
            and p["continue_minus_full_ft"] == a-b, "Invalid pair")
    return data


def chain(paths):
    """Verify every pair in order and retain prior rows for cumulative milestones."""
    runs, pin = parents(), PIN
    for path in paths:
        data = verify(json.loads(path.read_bytes()), runs, pin)
        runs = [dict(new, rows=old["rows"]+new["rows"])
                for old, new in zip(runs, data["runs"], strict=True)]
        pin = file_sha256(path)
    return runs, pin


def transitions(parent, rows):
    """Sum eight adjacent comparisons, including the first against its verified parent."""
    require(tuple(r["step"] for r in rows) == next_steps(parent["step"]), "Incomplete transition block")
    out = {}
    for name in ("exact", "groups"):
        counts = {k: 0 for k in ("retained", "lost", "gained")}
        previous = parent[name]
        for row in rows:
            change = row[name+"_change"]
            require(change["retained"]+change["lost"] == previous
                    and change["retained"]+change["gained"] == row[name], "Broken transition")
            for key in counts:
                counts[key] += change[key]
            previous = row[name]
        out[name] = counts
    out["forced_exact"] = {k: sum(r["patches"][k]["exact"] for r in rows) for k in ("support", "wrong")}
    out["flips"] = {k: sum(r["edits"][k]["flips"] for r in rows) for k in ("key", "order")}
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--earlier", type=Path)
    parser.add_argument("--previous", type=Path, nargs="+", default=[])
    a = parser.parse_args()
    if bool(a.source) != bool(a.earlier):
        parser.error("Supply both private directories together")
    prior, pin = chain(a.previous)
    steps = next_steps(prior[0]["receipt"]["cursor"])
    if a.source:
        runs, flags = zip(*(reduce_one(a.source, a.earlier, r, steps) for r in prior), strict=True)
        data = verify(dict(runs=runs, paired=contrast(*flags)), prior, pin)
        with a.report.open("x") as stream:
            print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=stream)
    result = verify(json.loads(a.report.read_bytes()), prior, pin)
    print(file_sha256(a.report), result["paired"])
    for old, run in zip(prior, result["runs"], strict=True):
        print(run["branch"], run["milestones"])
        print(run["branch"], transitions(old["rows"][-1], run["rows"]))


if __name__ == "__main__":
    main()
