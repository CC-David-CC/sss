"""Check v10 matched views and the invariance guaranteed by masking."""

from pathlib import Path

from sss.suites.ascii_school.dnpa_interference import ARMS, generate, select
from .audit_dnpa_v9 import audit_membership

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v10"


def check_sibling(h):
    request = h["edits"]["request"]
    if (request["flips"][1] or request["route_flips"][1] or request["state_delta"][1]
            or request["both"][1] != h["readers"][1]):
        raise ValueError("Masked reader depended on a hidden sibling")


def audit(root=ROOT):
    contrasts = {"masked_ste-ste", "masked_soft-soft", "shift_ste-ste", "shift_soft-soft",
                 "soft-ste", "masked_soft-masked_ste"}
    groups, summary = audit_membership(root, ARMS, generate, select, contrasts, set(ARMS[2:]))
    for (_, arm), rows in groups.items():
        if arm.startswith("masked_"):
            for row in rows:
                for h in row["heldout"].values():
                    check_sibling(h)
    return groups, summary


if __name__ == "__main__":
    groups, summary = audit()
    for arm in ARMS:
        print(arm, [r["transfer"]["groups"]["kept"] for r in summary["results"][arm]])
