"""Branch a verified dense checkpoint into isolated research-only studies."""

import argparse
import json
import shutil
from pathlib import Path
from sss.suites.ascii_school import interventions as study
from sss.records import digest, canonical
from sss.suites.ascii_school.plateau import read_run
from sss_integration.ascii_school_cuda import load_checkpoint, save_checkpoint


def fork(source, checkpoint, destination, mode):
    n = study.boundary(mode)
    initial, rows = read_run(source, n)
    packet = load_checkpoint(checkpoint)
    meta = packet["meta"]
    r = rows[-1]
    if (
        meta["round"] != n
        or meta["step"] != n * 64
        or meta["initial"] != initial
        or meta["candidate"]["candidate_sha256"] != r["candidate"]
        or meta["tokens"] != r["tokens"]
    ):
        raise ValueError("Wrong parent checkpoint")
    destination.mkdir(mode=0o700, parents=True, exist_ok=False)
    shutil.copyfile(source / "baseline.json", destination / "baseline.json")
    for i in range(1, n + 1):
        folder = f"r{i:06d}"
        (destination / folder).mkdir(mode=0o700)
        for name in ("assessment.json", "training.json"):
            shutil.copyfile(source / folder / name, destination / folder / name)
    meta["contract"] = study.contract(meta["contract"], mode)
    meta["intervention"] = dict(parent=r["candidate"], mode=mode, after=n)
    save_checkpoint(destination, "slot0", packet, 11 * 2**30)
    (destination / "head.json").write_bytes(
        canonical(dict(slot="slot0", digest=digest(meta)))
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("source", "checkpoint", "destination"):
        p.add_argument(name, type=Path)
    p.add_argument("mode", choices=study.TABLES + study.UPDATES)
    args = p.parse_args()
    fork(**vars(args))
