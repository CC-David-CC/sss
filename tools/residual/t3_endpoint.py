"""Pin a round-32 T3 endpoint from training receipts before any scoring."""

import argparse
import json
from pathlib import Path

from sss.records import digest, file_sha256


def pin(run, copy, seed, k):
    def read(path):
        return json.loads((run / path).read_bytes())

    boot = read("baseline.json")
    depth = boot["depth_screen"]
    if (read("head.json")["slot"] != "slot0" or depth["forward"] != 3 or depth["backward"] != k
            or depth["physical"] != 8 or depth["precision"] != "fp32"):
        raise ValueError("Wrong treatment")
    steps = 0
    for i in range(1, 33):
        folder = f"r{i:06d}"
        training = read(folder + "/training.json")
        outcome = read(folder + "/assessment.json")
        if (training["steps"] != 64 or training["examples"] != 2048 or outcome["row"]["round"] != i
                or digest(outcome["selection"]) != training["selection"]):
            raise ValueError("Wrong training history")
        steps += training["steps"]
    checksum = file_sha256(copy / "slot0.pt")
    for directory in (run, copy):
        if (directory / "slot0.sha256").read_text().split() != [checksum, "slot0.pt"]:
            raise ValueError("Checkpoint mismatch")
    if file_sha256(run / "slot0.pt") != checksum:
        raise ValueError("Changed source")
    return dict(seed=seed, k=k, round=32, step=steps, checkpoint=checksum,
                candidate=training["candidate_sha256"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("copy", type=Path)
    parser.add_argument("--seed", type=int, choices=(5211, 5212, 5213), required=True)
    parser.add_argument("--k", type=int, choices=(1, 2, 3), required=True)
    args = parser.parse_args()
    run = args.root / str(args.seed) / f"t3k{args.k}"
    if args.copy.resolve().is_relative_to(run.resolve()):
        parser.error("Keep the sealed copy separate from training")
    result = pin(run, args.copy, args.seed, args.k)
    path = args.copy / "endpoint.json"
    with path.open("x") as f:
        json.dump(result, f, sort_keys=True)
    path.chmod(0o400)


if __name__ == "__main__":
    main()
