"""Branch a verified balanced round-64 checkpoint into isolated research-only studies."""

import argparse
import json
import shutil
from pathlib import Path
from sss.records import digest, canonical
from sss.suites.ascii_school.plateau import read_run
from sss_integration.ascii_school_cuda import load_checkpoint, save_checkpoint


def fork(source, checkpoint, destination, mode):
    if mode not in ("reuse", "independent"):
        raise ValueError("Unknown intervention")
    initial, rows = read_run(source, 64)
    packet = load_checkpoint(checkpoint)
    meta = packet["meta"]
    r = rows[-1]
    if (
        meta["round"] != 64
        or meta["initial"] != initial
        or meta["candidate"]["candidate_sha256"] != r["candidate"]
        or meta["tokens"] != r["tokens"]
    ):
        raise ValueError("Wrong parent checkpoint")
    destination.mkdir(mode=0o700, parents=True, exist_ok=False)
    shutil.copyfile(source / "baseline.json", destination / "baseline.json")
    for i in range(1, 65):
        folder = f"r{i:06d}"
        (destination / folder).mkdir(mode=0o700)
        for name in ("assessment.json", "training.json"):
            shutil.copyfile(source / folder / name, destination / folder / name)
    meta["contract"] = digest([meta["contract"], "table-practice-v1", mode])
    meta["intervention"] = dict(parent=r["candidate"], mode=mode, after=64)
    save_checkpoint(destination, "slot0", packet, 11 * 2**30)
    (destination / "head.json").write_bytes(
        canonical(dict(slot="slot0", digest=digest(meta)))
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("source", "checkpoint", "destination"):
        p.add_argument(name, type=Path)
    p.add_argument("mode", choices=("reuse", "independent"))
    args = p.parse_args()
    fork(**vars(args))
