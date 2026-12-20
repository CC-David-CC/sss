"""Run two independent CUDA processes plus one checkpoint replay on a miniature MoE."""

import json
import argparse
import os
import subprocess
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("root", type=Path)
    args = p.parse_args()
    args.root.mkdir(mode=0o700)
    script = """
import torch,runpy
from sss_integration.ascii_school_cuda import PROFILES
PROFILES["mini"]=(2,128,256,4,2,4,2)
runpy.run_module("sss_integration.ascii_research",run_name="__main__")
"""
    for name, n in (("direct", 2), ("split", 1), ("split", 2)):
        root = args.root / name
        subprocess.run(
            [
                sys.executable,
                "-B",
                "-c",
                script,
                args.bank,
                root,
                "--seed",
                "4201",
                "--profile",
                "mini",
                "--until",
                str(n),
                "--scratch",
                root / "scratch",
                "--moments",
                root / "moments",
            ],
            check=True,
            env=dict(os.environ, CUBLAS_WORKSPACE_CONFIG=":4096:8"),
        )
    for i in [1, 2]:
        folder = f"r{i:06d}"

        def read(name, file):
            return json.loads((args.root / name / folder / file).read_bytes())

        for file, keys in (
            ("training.json", ("candidate_sha256", "selection", "nll")),
            ("assessment.json", ("fresh", "familiar", "passed", "scores")),
        ):
            a, b = [read(name, file) for name in ("direct", "split")]
            for k in keys:
                if a[k] != b[k]:
                    raise ValueError(f"Mismatch in {folder} {k}")
        print("MATCH", folder, read("direct", "training.json")["candidate_sha256"])


if __name__ == "__main__":
    main()
