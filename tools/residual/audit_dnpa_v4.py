"""Cross-check reader-credit aggregates and practice orders without a training runtime."""

import json
from pathlib import Path
from statistics import mean

from sss.records import digest
from sss.suites.ascii_school.dnpa_generalization import panel_ids
from sss.suites.ascii_school.dnpa_reader_report import ARMS, SEEDS, STEPS, schedule
from sss.suites.ascii_school.dnpa_readers import reader_panels
from .audit_dnpa_v3 import check_counts

ROOT = Path(__file__).resolve().parents[2] / "docs/residual/dnpa-v4"


def audit(root=ROOT):
    panels = reader_panels()
    ids = panel_ids(panels)
    for split, size in (("practice", 1536), ("validation", 192), ("heldout", 192)):
        overlap = sum(bool(set(t.trace(t.paths[0])) & set(t.trace(t.paths[1]))) for t in panels[split])
        if len(panels[split]) != size or overlap != 2 * size // 3:
            raise ValueError("Unexpected reader overlap")
    parents = {r["seed"]: r["training"]["student"] for r in map(json.loads,
               (root.parent / "dnpa-v3/curves.jsonl").read_text().splitlines())
               if r["arm"] == "router" and r["step"] == 384}
    summary = json.loads((root / "summary.json").read_text())
    results = summary["results"]
    index = {}
    for row in map(json.loads, (root / "curves.jsonl").read_text().splitlines()):
        h = row["heldout"]
        key = row["seed"], row["arm"], h["step"]
        if key in index or row["training"]["step"] != h["step"]:
            raise ValueError("Checkpoint mismatch")
        check_counts(h, "heldout", True)
        if (not 0 <= h["rank"] <= 128 or (h["branch"] is None) != (h["step"] == 0)
                or not 0 <= h["pending"].get("terminal_use", 0) <= 384):
            raise ValueError("Unexpected diagnostic")
        index[key] = row
    if set(index) != {(s, a, t) for s in SEEDS for a in ARMS for t in STEPS} or set(results) != set(ARMS):
        raise ValueError("Unmatched experiment")
    for i, s in enumerate(SEEDS):
        if len({(index[s, a, 0]["training"]["student"], index[s, a, 0]["training"]["predictor"])
                for a in ARMS}) != 1:
            raise ValueError("Different initialization")
        for t in STEPS[:2]:
            if index[s, "edge", t]["training"] != index[s, "edge24", t]["training"]:
                raise ValueError("Unmatched teacher window")
        order = digest(schedule(s))
        for arm in ARMS:
            r = results[arm][i]
            spec, times = r["spec"], r["times"]
            if (spec["arm"] != arm or spec["seed"] != s or spec["panels"] != ids
                    or spec["parent"] != parents[s] or spec["order"] != order):
                raise ValueError("Unmatched parent or task")
            early = arm not in ("exact", "delayed")
            if ((times["release_s"] is not None) != early
                    or (early and (not times["ready_s"] <= times["release_s"] < times["feedback_s"]
                                   or abs(times["feedback_s"] - times["release_s"] - times["lead_s"]) > 1e-10))):
                raise ValueError("Feedback chronology")
            rows = [index[s, arm, t]["heldout"] for t in STEPS]
            if sum(h["probe_s"] for h in rows) != r["probe_s"]:
                raise ValueError("Probe timing")
            for unit, field, size in (("groups", "all_correct", 192), ("answers", "correct", 384)):
                a, b, c = (rows[j][field] for j in (0, 3, 4))
                kept = r["kept_" + unit]
                if (c != r[unit] or not max(0, b+c-a-size) <= kept <= min(size-a, b, c)
                        or r[unit + "_per_s"] != kept / (r["train_s"] + r["probe_s"])):
                    raise ValueError("Retention mismatch")
    for key, row in summary["effects"].items():
        left, right = key.split("-")
        counts = [x["kept_groups"] - y["kept_groups"]
                  for x, y in zip(results[left], results[right], strict=True)]
        if counts != row["counts"] or abs(mean(counts)/192 - row["effect"]) > 1e-10:
            raise ValueError("Paired effect mismatch")
    return index, summary


if __name__ == "__main__":
    index, summary = audit()
    print("Verified three panels, three parent identities and", len(index), "observations")
    for arm, rows in summary["results"].items():
        print(arm, [r["kept_groups"] for r in rows])
