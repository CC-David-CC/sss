"""Bind the two 1,024-epoch curves to the frozen 512-epoch comparison and endpoint seals."""

import argparse
import json
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from .audit_structured_delayed import ROOT, check_row, compact, comparable, milestones, read, require
from .structured_postfit import POST, contrast, verify as verify_parent

STEPS = POST+tuple(range(55296, 98305, 6144))
BASE = ROOT.parent/"post-fit/pair.json"
ANCHOR = "9f80ecb491ab4562367b3bd5e1e50db6d1469da15e1040faeb1ddd5c8898976c"


def order():
    rng = Random(7310)
    return digest([x for _ in range(1024) for x in rng.sample(range(768), 768)])


def parents():
    require(file_sha256(BASE) == ANCHOR, "Different 512 epoch report")
    return verify_parent(json.loads(BASE.read_bytes()))["runs"]


def check_one(run, prior, expected):
    rows, receipt = run["rows"], run["receipt"]
    require(run["parent"] == ANCHOR and run["order"] == expected and tuple(run["schedule"]) == STEPS
            and run["train_tokens"] == 800*STEPS[-1] and tuple(r["step"] for r in rows) == STEPS
            and all(run[k] == prior[k] for k in ("branch", "seed", "records", "parameters", "initial",
                                                  "restart", "validation", "practice", "torch")), "Wrong replay")
    require(len(prior["rows"]) == 20 and all(comparable(old) == comparable(new) for old, new in
            zip(prior["rows"], rows[:20], strict=True)), "Anchor mismatch")
    require(receipt["cursor"] == STEPS[-1] and receipt["model"] == rows[-1]["model"]
            and 365000000 < receipt["size"] < 400000000 and len(receipt["sha256"]) == 64
            and len(bytes.fromhex(receipt["sha256"])) == 32
            and min(receipt["prepare_s"], receipt["write_s"], receipt["archive_s"], run["setup_s"]) > 0,
            "Endpoint mismatch")
    for i, row in enumerate(rows):
        check_row(row, rows[i-1] if i else None, run["branch"])
    require(run["milestones"] == milestones(rows), "Milestone mismatch")


def reduce_one(path, seal):
    info, rows = read(path)
    require(len(rows) == len(STEPS), "Incomplete curve")
    receipt = json.loads(path.with_suffix(".receipt.json").read_bytes())
    checksum, size, seconds = seal.read_text().split()
    require((checksum, int(size)) == (receipt["sha256"], receipt["size"]), "Archive mismatch")
    receipt["archive_s"] = float(seconds)
    summary = [compact(row, rows[i-1] if i else None) for i, row in enumerate(rows)]
    require(all(len(z["groups"]) == 48 and set(z["groups"]) <= {0, 1} for z in rows), "Invalid mask")
    retained = [a*b for a, b in zip(rows[-2]["groups"], rows[-1]["groups"], strict=True)]
    return dict(info, rows=summary, milestones=milestones(summary), receipt=receipt), retained


def verify(data):
    runs = data["runs"]
    expected = order()
    for run, prior in zip(runs, parents(), strict=True):
        check_one(run, prior, expected)
    a, b = [r["rows"][-1]["groups_change"]["retained"] for r in runs]
    p = data["paired"]
    n = [p[k] for k in ("both", "continue_only", "full_ft_only", "neither")]
    require(sum(n) == 48 and all(type(x) is int and x >= 0 for x in n)
            and a == n[0]+n[1] and b == n[0]+n[2] and p["continue_minus_full_ft"] == a-b,
            "Broken pair")
    return data


def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    if a.source:
        runs, flags = zip(*(reduce_one(a.source/"results"/(name+".jsonl"), a.source/(name+".archive"))
                            for name in ("continue", "full_ft")), strict=True)
        result = verify(dict(runs=runs, paired=contrast(*flags)))
        with a.report.open("x") as f:
            print(json.dumps(result, allow_nan=False, separators=(",", ":")), file=f)
    result = verify(json.loads(a.report.read_bytes()))
    print(file_sha256(a.report), result["paired"])
    for run in result["runs"]:
        print(run["branch"], run["milestones"])


if __name__ == "__main__":
    main()
