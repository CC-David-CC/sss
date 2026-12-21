"""Count attached evidence independently from 20% acceptance."""

import csv
import sys

from sss.suites.ascii_school.research_map import ROOT, parse
from sss.suites.ascii_school.triage import WAVES, ordered


def ledger():
    records = ordered(parse((ROOT / "RESEARCH.md").read_text()))
    for wave, _, groups in WAVES:
        for group, ids, probe in groups:
            items = [r for r in records if r["group"] == group and r["wave"] == wave]
            if tuple(r["id"] for r in items) != ids:
                raise ValueError("Group mismatch")
            missing = [r for r in items if r["evidence"] == "Planned"]
            yield {
                "wave": wave,
                "group": group,
                "categories": len(ids),
                "attached": len(ids) - len(missing),
                "planned": len(missing),
                "planned_ids": " ".join(str(r["id"]) for r in missing),
                "first_check": probe,
            }


if __name__ == "__main__":
    rows = list(ledger())
    w = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
