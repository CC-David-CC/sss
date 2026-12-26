"""Check K2 against the original T3 results without pooling probe replays."""

import json
from pathlib import Path

from sss.suites.ascii_school.levels import catalog
from sss.suites.ascii_school.residual_report import require
from .audit_t3_lookup import audit as anchors, check_probe, check_training
from .t3_middle import matches
from .t3_receipt import SEEDS


ROOT = Path(__file__).resolve().parents[2] / "docs/residual/t3-k2"


def verify(block):
    runs, prior = anchors()
    sizes = {"ascii."+k: v for k, v in catalog()["baseline"]["by_skill"].items()}
    pairs = {}
    for i, (seed, item) in enumerate(zip(SEEDS, block["middle"], strict=True)):
        run, probe = item["run"], item["probe"]
        require(run["seed"] == seed, "Wrong model order")
        check_training(run, sizes, pairs)
        check_probe(probe, run, "heldout")
        for ref in runs[2*i:2*i+2]:
            matches(run, ref)
    for name in ("plain", "declared"):
        for j, k in enumerate((1, 3)):
            def groups(probe):
                return probe["results"][name]["passes"][2]["groups"]
            diffs = [groups(item["probe"])-groups(prior["heldout"][2*i+j])
                     for i, item in enumerate(block["middle"])]
            effect = block["effects"][f"{name}-k2-k{k}"]
            require(effect["counts"] == diffs and abs(effect["effect"]-sum(diffs)/54) < 1e-12,
                    "Unmatched probe contrast")
    return block


def audit(root=ROOT):
    return verify(json.loads((root / "k2.json").read_bytes()))


if __name__ == "__main__":
    for item in audit()["middle"]:
        run = item["run"]
        row = run["rounds"][-1]
        print(run["seed"], row["exact"], row["retained"], row["fresh"])
