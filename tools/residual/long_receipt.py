"""Verify one explicitly selected low-bit scratch archive. Only numeric aggregates leave the host."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school import stability
from sss.suites.ascii_school.residual_report import require

from .scratch_receipt import GROUPS, PIN, REFERENCE, SEEDS, baseline, replay, torch

FIELDS = ("round", "tokens", "exact", "fresh", "gained", "lost", "retained")


def export(source, reference, bank, mode, seed, horizon, out):
    require(not out.exists() and out.parent.is_dir(), "New file only")
    require(file_sha256(bank / "manifest.json") == PIN, "Bank mismatch")
    ref, _ = baseline(reference)
    rows, _, proof = replay(
        source, mode, seed, stability.validation(bank), ref, horizon=horizon
    )
    public = []
    for x in rows:
        require(
            x["exact"] == sum(x["skills"].values())
            and x["fresh"] == sum(x["fresh_skills"].values()),
            "Wrong skill totals",
        )
        public.append([x[k] for k in FIELDS])
    packet = {
        "horizon": horizon,
        "proof": proof,
        "bank": PIN,
        "uniform": REFERENCE,
        "columns": FIELDS,
        "observations": public,
    }
    pending = out.with_suffix(".pending")
    with pending.open("x") as f:
        json.dump(packet, f, separators=(",", ":"))
        f.write("\n")
    pending.rename(out)
    print(mode, seed, horizon, public[-1], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("bank", type=Path)
    parser.add_argument("mode", choices=GROUPS["low"] + GROUPS["q3"])
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("horizon", type=int, choices=(128, 256))
    parser.add_argument("out", type=Path)
    torch.set_num_threads(1)
    export(**vars(parser.parse_args()))
