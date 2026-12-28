"""A single E2 reader and its two immutable controller snapshots. CPU evaluation only."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import torch

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import put, regular, stable
from .position_replay import compare
from .position_run import FOLDER, SEEDS, STEPS, _open, references
from .tapes import anchor, historical


PLAN = "ff609d41ca24bcf53c61c46384cf7d5a5a3016f5ec91d3a5fd955e2f7425fc65"
READERS = "1df72ee7b129033673babd84fcfd240b9cc6972a84c6c34e6a04c8b9e15a70ab"
ONLINE = "641eb859f1f04a5a46b6280d740218478a646c93464cd751e113e8f62c57fbca"
PANELS = ("validation", "fresh")


def _controllers(paths, seed):
    need(seed in SEEDS and len(paths) == len(STEPS), "Need exactly two readings of one seed")
    ref = references()
    policies = {}
    for path in paths:
        need(0 < regular(path)[2] < 1048576, "Bad checkpoint size")
        pin = sha256(path.read_bytes()).hexdigest()
        need(pin in ref, "Wrong checkpoint pin")
        expected, step, row = ref[pin]
        need(expected == seed and step not in policies, "Mismatched checkpoints")
        policies[step] = _open(stable(path, pin), seed, step, row)
    return policies, row


def run(root, seed, paths, online_file, panels=PANELS):
    need(seed in SEEDS and tuple(panels) in (PANELS, PANELS[:1], PANELS[1:]), "Wrong seed or panel")
    stable(FOLDER/"E2-POSITION-REPLAY/PLAN.md", PLAN)
    readers = json.loads(stable(FOLDER/"E2-READERS/controls.json", READERS))
    online = json.loads(stable(online_file, ONLINE))
    policies, reference = _controllers(paths, seed)
    reader, = [p for p in readers["readers"] if p["seed"] == seed]
    folder = root/reader["identity"]
    need(folder.resolve() == folder and root.is_absolute() and 0 < regular(folder/"complete.json")[2] < 16384
         and 0 < regular(folder/"private.json")[2] < 2*1024*1024, "Unexpected census input")
    data = anchor(root, seed)
    need(data["entry"]["checkpoint"] == reader["checkpoint"] == reference["parent"]
         and data["entry"]["model"] == reader["model"] and data["code"] == readers["replay_code"],
         "Changed field reader")
    summaries = {}
    for panel in panels:
        episodes, tape = historical(data, panel)
        summaries[panel] = compare(policies, tape, episodes, panel, online[f"{seed}/{panel}"], reference)
    return dict(design="position-replay-v1", plan=PLAN, online=ONLINE, seed=seed, reader=reader["model"],
                policies={str(step): reference["models"][str(step)]["model"] for step in STEPS},
                panels=summaries)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, help="Absolute path to the original E2 reader ledger")
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("paths", nargs=2, type=Path)
    p.add_argument("--online", type=Path, default=FOLDER/"E2-ONLINE/scores.json")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--panel", choices=PANELS)
    args = p.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    result = run(args.root, args.seed, args.paths, args.online, (args.panel,) if args.panel else PANELS)
    print(put(args.out, result))


if __name__ == "__main__":
    main()
