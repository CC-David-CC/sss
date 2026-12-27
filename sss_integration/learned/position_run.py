"""Inspect only the six previously identified binary E2 controller snapshots."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import torch

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import put, regular, sha, stable
from ..dnpa_probe import identity
from .controller import Policy, SETTINGS
from .position import inspect_policy


REFERENCE = "b79196dc89ddde232d53fc33eb0214d0e4137740372b14c52f460d9d3da17d75"
PLAN = "78b48a87663778c66463785ad0122a47169c251c08edce8a7f39371d5c549786"
FOLDER = Path(__file__).resolve().parents[2]/"docs/residual/learned-composition"
SEEDS = (7612, 7613, 7614)
STEPS = (9216, 12288)


def references():
    stable(FOLDER/"E2-POSITION/PLAN.md", PLAN)
    rows = json.loads(stable(FOLDER/"E2-POLICIES/scores.json", REFERENCE))["runs"]
    need(set(rows) == {f"{seed}-binary" for seed in SEEDS}, "Wrong source cohort")
    expected = {}
    for seed in SEEDS:
        row = rows[f"{seed}-binary"]
        for step in STEPS:
            model = row["models"][str(step)]
            need(model["pin"] not in expected and all(sha(v) for v in model.values()), "Bad pins")
            expected[model["pin"]] = (seed, step, row)
    return expected


def _open(raw, seed, step, row):
    spec = row["models"][str(step)]
    need(sha256(raw).hexdigest() == spec["pin"], "Unexpected controller input")
    obj = torch.load(BytesIO(raw), map_location="cpu", weights_only=True)
    r = obj["identity"]
    need(r["experiment"] == "E2" and r["arm"] == row["arm"] == "binary"
         and r["size"] == row["reader_parameters"] == 30451712 and r["seed"] == row["seed"] == seed
         and r["bank"] == row["bank"] and r["parent"] == row["parent"]
         and r["order"] == row["matched_order"] and sha(r["protocol"]), "Wrong history")
    need(obj["version"] == 1 and obj["step"] == step and obj["cursor"] == 8*step
         and obj["settings"] == SETTINGS and obj["model"] == spec["model"], "Wrong reading")
    with torch.random.fork_rng(devices=[]):
        policy = Policy().eval().requires_grad_(False)
    policy.load_state_dict(obj["policy"], strict=True)
    need(sum(p.numel() for p in policy.parameters()) == row["controller_parameters"] == 24648
         and identity(policy) == spec["model"], "Wrong controller parameters")
    return policy


def collect(files):
    expected = references()
    need(len(files) == len(expected), "Need all six checkpoints")
    submitted = {}
    for f in files:
        info = regular(f)
        need(0 < info[2] <= 1024*1024, "Wrong checkpoint size")
        pin = sha256(f.read_bytes()).hexdigest()
        need(regular(f) == info and pin in expected and pin not in submitted, "Wrong or repeated file")
        submitted[pin] = f
    results = []
    for pin, (seed, step, row) in expected.items():
        p = _open(stable(submitted[pin], pin), seed, step, row)
        result = inspect_policy(p)
        # Reproduce the published unassisted actions before reporting interventions.
        for order, data in result["modes"]["native"]["orders"].items():
            actual = "AB" if order == "BA" else order
            need(data["relations"] == {actual: 12} and data["eligible"] == 12
                 and all(x[0] == x[2] == x[3] == 12 for x in data["fields"]),
                 "Native action mismatch")
        results.append(dict(seed=seed, step=step, **result))
    return dict(design="E2-position-v1", plan=PLAN, cohort=REFERENCE, results=results)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("controllers", type=Path, nargs=6, help="Six controller.pt paths in any order")
    p.add_argument("--out", type=Path, required=True, help="New aggregate file")
    args = p.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    print(put(args.out, collect(args.controllers)))


if __name__ == "__main__":
    main()
