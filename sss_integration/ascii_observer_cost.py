"""CPU-only paired observer measurements outside the accuracy cohorts."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import canonical

from .ascii_residual_fixture import HORIZON, panels, run_arm


def main():
    p = argparse.ArgumentParser()
    p.add_argument("sealed", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    bank = panels()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
    seed = 4201
    src = args.sealed / f"parent-{seed}/parent.pt"
    rows = []
    for arm in ("D", "F", "P4"):
        start = json.loads((args.sealed / f"{seed}-{arm}/run.json").read_bytes())
        for pair in range(3):
            states = []
            for interval in (0, 1) if pair % 2 == 0 else (1, 0):
                dst = args.output / f"{arm}-{pair}-{interval}"
                run_arm(
                    src,
                    dst,
                    bank,
                    seed,
                    arm,
                    start["config"]["parent"],
                    start["config"]["code"],
                    observe=interval,
                )
                rounds = [dst / f"r{i:06d}" for i in range(1, HORIZON + 1)]
                train = [json.loads((d / "training.json").read_bytes()) for d in rounds]
                obs = [json.loads((d / "assessment.json").read_bytes()) for d in rounds]
                states.append([r["candidate_sha256"] for r in train])
                rows.append(
                    {
                        "arm": arm,
                        "seed": seed,
                        "pair": pair,
                        "observer": interval,
                        "training_s": sum(r["seconds"] for r in train),
                        "wall_s": sum(r["wall_s"] for r in obs),
                        "sample_s": sum(r["observer_s"] for r in obs),
                        "rounds": len(rounds),
                        "bytes": sum(
                            f.stat().st_size for d in rounds for f in d.iterdir()
                        ),
                    }
                )
            if states[0] != states[1]:
                raise ValueError("Observer changed training")
    (args.output / "timings.json").write_bytes(canonical(rows))


if __name__ == "__main__":
    main()
