"""Aggregate frozen replay scores without exporting any question or answer."""

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from . import SKILLS
from .plateau import read_run

CODECS = ("fp32", "bf16", "sym8", "sym4", "q4_k", "mixed_k")


def checked(packet, original, seed, arm, library):
    if (
        packet["candidate"] != original["candidate"]
        or packet["seed"] != seed
        or packet["round"] != original["round"]
        or packet["ggml"] != library
        or packet["schedule"] != ("quarter" if arm == "quarter" else "constant")
        or set(packet["scores"]) != set(CODECS)
    ):
        raise ValueError("Replay identity mismatch")
    for codec in CODECS:
        s = packet["scores"][codec]
        if (
            set(s["skills"]) != set(SKILLS)
            or sum(s["skills"].values()) != s["exact"]
            or any(
                type(n) != int or not 0 <= n <= 675
                for n in [*s["skills"].values(), s["exact"], s["gained"], s["lost"]]
            )
            or s["exact"] != original["exact"] + s["gained"] - s["lost"]
            or s["lost"] > original["exact"]
            or s["gained"] > 675 - original["exact"]
            or s["bytes"] <= 0
            or not math.isfinite(s["loss"])
            or s["loss"] < 0
        ):
            raise ValueError("Invalid quantized score")
        if codec == "fp32" and (
            {"ascii." + k: v for k, v in s["skills"].items()} != original["skills"]
            or s["gained"]
            or s["lost"]
        ):
            raise ValueError("Original score mismatch")
        yield dict(
            arm=arm,
            seed=seed,
            round=original["round"],
            candidate=original["candidate"],
            ggml=library,
            codec=codec,
            **{k: s[k] for k in ("bytes", "exact", "gained", "lost", "loss")},
            **{k: s["skills"][k] for k in SKILLS},
        )


def export(source, results, arm, end, library):
    first = 1 if arm == "dense" else 257
    if (
        end < first
        or len(library) != 64
        or any(c not in "0123456789abcdef" for c in library)
    ):
        raise ValueError("Invalid endpoint or library")
    writer = None
    for seed in (4201, 4202, 4203):
        rows = read_run(source / str(seed), end)[1]
        for row in rows[first - 1 :]:
            f = results / arm / str(seed) / f"r{row['round']:06d}.json"
            for entry in checked(json.loads(f.read_bytes()), row, seed, arm, library):
                if writer is None:
                    writer = csv.DictWriter(
                        sys.stdout, fieldnames=list(entry), lineterminator="\n"
                    )
                    writer.writeheader()
                writer.writerow(entry)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("results", type=Path)
    p.add_argument("arm", choices=("dense", "constant", "quarter"))
    p.add_argument("end", type=int)
    p.add_argument("library")
    export(**vars(p.parse_args()))
