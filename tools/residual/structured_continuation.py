"""Verify both private resumes and publish only paired development totals."""

import argparse
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from .audit_structured_delayed import check_row, compact, milestones, read, require
from .structured_extension import BASE, STEPS as OLD, verify as previous
from .structured_postfit import contrast

PRIOR = BASE.with_name("extended.json")
PIN = "0bdd3aad7e39913e19e71c27b82d8fdeaaab9f94b73207a0bf23a0460d369595"
STEPS = tuple(range(104448, 147457, 6144))


def order():
    rng = Random(7310)
    return digest([v for _ in range(STEPS[-1]//96) for v in rng.sample(range(768), 768)])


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
    header, original = read(path)
    require(header == {k: v for k, v in prior.items() if k not in ("rows", "receipt", "milestones")}
            and tuple(r["step"] for r in original) == OLD, "Wrong source history")
    for i, (r, public) in enumerate(zip(original, prior["rows"], strict=True)):
        present(r, "correct")
        present(r, "groups")
        require(compact(r, original[i-1] if i else None) == public, "Source observation changed")
    return original[-1]


def reduce_one(source, earlier, prior):
    name = prior["branch"]
    last = history(earlier/"results"/f"{name}.jsonl", prior)
    path = source/"results"/f"{name}.jsonl"
    info, raw = read(path)
    require(tuple(r["step"] for r in raw) == STEPS, "Incomplete resume")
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


def validate(run, prior, expected):
    rows, seal, proof = run["rows"], run["receipt"], run["split"]
    start = prior["rows"][-1]
    require(run["parent"] == PIN and run["model"] == start["model"]
            and run["checkpoint"] == prior["receipt"]["sha256"]
            and all(run[k] == prior[k] for k in ("seed", "branch", "torch"))
            and run["order"] == expected and tuple(run["schedule"]) == STEPS
            and tuple(r["step"] for r in rows) == STEPS and run["train_tokens"] == 39321600,
            "Resume lineage changed")
    require((proof["split"], proof["step"]) == (1, 2) and len(bytes.fromhex(proof["model"])) == 32
            and proof["model"] != run["model"], "Bad split")
    require(seal["cursor"] == STEPS[-1] and seal["model"] == rows[-1]["model"]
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


def verify(data):
    runs, p = data["runs"], data["paired"]
    expected = order()
    for run, prior in zip(runs, parents(), strict=True):
        validate(run, prior, expected)
    a, b = [r["rows"][-1]["groups_change"]["retained"] for r in runs]
    both, left, right, neither = [p[k] for k in ("both", "continue_only", "full_ft_only", "neither")]
    require(all(type(n) is int and n >= 0 for n in (both, left, right, neither))
            and both+left+right+neither == 48 and a == both+left and b == both+right
            and p["continue_minus_full_ft"] == a-b, "Invalid pair")
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--earlier", type=Path)
    a = parser.parse_args()
    if bool(a.source) != bool(a.earlier):
        parser.error("Supply both private directories together")
    if a.source:
        runs, flags = zip(*(reduce_one(a.source, a.earlier, r) for r in parents()), strict=True)
        data = verify(dict(runs=runs, paired=contrast(*flags)))
        with a.report.open("x") as stream:
            print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=stream)
    result = verify(json.loads(a.report.read_bytes()))
    print(file_sha256(a.report), result["paired"])
    for run in result["runs"]:
        print(run["branch"], run["milestones"])


if __name__ == "__main__":
    main()
