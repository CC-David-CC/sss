"""Check an event copy against an independently pinned later archive."""

import json
import sys
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_school_cuda import load_checkpoint

from .capture_drop import zeroes
from .tool_drops import replay


def verify(folder, archive, pin, checkpoint):
    event = read(folder / "event.json")
    n = event["round"]
    seed = event["seed"]
    slot = f"slot{n % 2}"
    path = folder / (slot + ".pt")
    require(file_sha256(path) == checkpoint, "Invalid checkpoint")
    require(
        (folder / (slot + ".sha256")).read_text().split() == [checkpoint, path.name],
        "Invalid sidecar",
    )
    source = archive / "source.sha256"
    require(file_sha256(source) == pin, "Invalid archive")
    hashes = dict(line.split()[::-1] for line in source.read_text().splitlines())
    prefix = f"r{n:06d}/"
    for name in ("assessment.json", "training.json"):
        key = prefix + name
        require(file_sha256(archive / key) == hashes[key], "Invalid history")
    require(
        file_sha256(folder / "assessment.json") == hashes[prefix + "assessment.json"],
        "Wrong event",
    )
    a = read(folder / "assessment.json")
    t = read(archive / prefix / "training.json")
    m = load_checkpoint(path)["meta"]
    require(
        read(folder / "head.json") == {"slot": slot, "digest": digest(m)}
        and m["round"] == n == a["row"]["round"]
        and m["step"] == 64 * n
        and m["tokens"] == a["row"]["tokens"]
        and m["candidate"]["candidate_sha256"] == t["candidate_sha256"]
        and t["selection"] == digest(a["selection"])
        and event["skills"] == zeroes(a)
        and event["skills"]
        and archive.name.startswith(f"dense-{seed}-"),
        "Inconsistent capture",
    )
    return (
        path,
        {"seed": seed, "checkpoint": checkpoint, "candidate": t["candidate_sha256"]},
        n,
        a,
    )


if __name__ == "__main__":
    bank, folder, archive, pin, checkpoint = sys.argv[1:]
    path, proof, n, a = verify(Path(folder), Path(archive), pin, checkpoint)
    rows = list(replay(Path(bank), path, proof, n))
    for row in rows:
        row["official"] = a["scores"]["ascii." + row["skill"]]["passed"]
    print(json.dumps(rows))
