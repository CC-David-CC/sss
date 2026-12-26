"""Check exposure budgets and same-state interventions alongside the v11 identities."""

from pathlib import Path

from sss.suites.ascii_school import dnpa_exposure
from .audit_dnpa_v11 import audit as audit_sharing

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v12"


def swaps(h, arm):
    if set(h["swaps"]) != {"always", "never", "oracle"}:
        raise ValueError("Incomplete interventions")
    for label, edit in h["swaps"].items():
        lost, rescued = edit["lost"], edit["rescued"]
        if (not 0 <= lost <= h["both"] or not 0 <= rescued <= 768-h["both"]
                or edit["both"] != h["both"]-lost+rescued
                or (label == arm or label == "always" and arm == "zero") and (lost or rescued)):
            raise ValueError("Inconsistent intervention")


def audit(root=ROOT):
    groups, summary = audit_sharing(root, protocol=dnpa_exposure)
    for (seed, arm), trajectory in groups.items():
        for i, r in enumerate(trajectory):
            swaps(r["heldout"], arm)
            if arm.startswith("open_") and 0 < r["training"]["step"] <= dnpa_exposure.OPEN:
                work = r["practice"]
                if work["opened"] != 32*work["updates"]:
                    raise ValueError("Early exposure missing")
            if i == 0 and arm.startswith("open_"):
                base = groups[seed, arm.removeprefix("open_")][0]["heldout"]
                if any(v != base[k] for k, v in r["heldout"].items() if k != "probe_s"):
                    raise ValueError("Mismatched initial decisions")
    return groups, summary


if __name__ == "__main__":
    groups, summary = audit()
    for a, runs in summary["results"].items():
        print(a, [x["kept"] for x in runs])
