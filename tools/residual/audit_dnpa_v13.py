"""Verify the time course and actual counts of sibling access."""

from pathlib import Path

from sss.suites.ascii_school import dnpa_quota
from .audit_dnpa_v11 import audit as audit_sharing
from .audit_dnpa_v12 import swaps

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v13"


def check_budget(arm, trajectory):
    total = 0
    schedule = arm.split("_")[0] if "_" in arm else "free"
    fixed = {"always": 32, "zero": 32, "never": 0}
    for row in trajectory:
        h = row["heldout"]
        swaps(h, arm)
        if sum(h["opened"]) != fixed.get(arm, 16)*48:
            raise ValueError("Wrong free access count")
        if not row["training"]["step"]:
            continue
        work = row["practice"]
        end = row["training"]["step"]
        expected = 0
        for t in range(end-work["updates"], end):
            decision = dnpa_quota.override(schedule, t)
            expected += fixed.get(arm, 16 if decision is None else 32*int(decision))
        if work["opened"] != expected:
            raise ValueError("Wrong exposure window")
        total += work["opened"]
        if end in (16, 96) and total != end*fixed.get(arm, 16):
            raise ValueError("Wrong cumulative access")


def audit(root=ROOT):
    groups, summary = audit_sharing(root, protocol=dnpa_quota)
    for (seed, arm), trajectory in groups.items():
        check_budget(arm, trajectory)
        if arm == "free_mean":
            for x, y in zip(trajectory, groups[seed, "static"], strict=True):
                if x["training"] != y["training"] or x["practice"] != y["practice"]:
                    raise ValueError("Uniform marginal changed allocation")
    return groups, summary


if __name__ == "__main__":
    groups, summary = audit()
    for a, runs in summary["results"].items():
        print(a, [x["kept"] for x in runs])
