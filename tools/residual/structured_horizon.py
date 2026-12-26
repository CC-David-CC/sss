"""Check long-run controls and summarize gains without exporting individual outcomes."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.structured_replication import SEEDS, fingerprint, views
from sss.suites.ascii_school.structured_schedule import indices
from sss.suites.ascii_school.structured_teaching import panels
from .audit_structured_locator import require
from .audit_structured_replication import check_eval, reduce_eval
from .structured_smoke import CELLS, ROOT, turnover

PUBLIC = ROOT.parent / "delayed" / "copy.json"
KEYS = [(seed, cell) for seed in SEEDS for cell in CELLS[:2]]


def sustained(before, penultimate, final):
    """Paired snapshot transition from 768 to both late measurements."""
    for row in (penultimate, final):
        turnover(before, row)
    triples = list(zip(before, penultimate, final, strict=True))
    new = triples.count((0, 1, 1))
    lost = triples.count((1, 0, 0))
    return dict(new=new, lost=lost, net=new-lost, recovered=triples.count((1, 0, 1)),
                transient=triples.count((0, 1, 0)), late=triples.count((0, 0, 1)),
                persistent=triples.count((1, 1, 1)), last_loss=triples.count((1, 1, 0)),
                never=triples.count((0, 0, 0)))


def controls(row):
    m = row["stages"][-1]
    c = row["controls"]
    gap = m["exact"]-max(row["patches"]["closed"]["exact"], c["permuted"]["exact"])
    return m["exact"] >= 44 and m["edits"]["needed"]["both"] >= 39 and gap >= 3


def aggregate(root):
    out = []
    for seed, cell in KEYS:
        path = root / str(seed) / (cell+"-repeat-main") / "run.json"
        raw = json.loads(path.read_bytes())
        steps = raw["rows"]
        rows = [dict(reduce_eval(t, steps[i-1] if i else None), peak=t["peak"]) for i, t in enumerate(steps)]
        out.append(dict(design=raw["design"], restart=raw["restart"], rows=rows,
                        setup_s=raw["overhead"][0]["setup_s"], valid=controls(rows[-1])))
    return verify(out)


def verify(data):
    expected = fingerprint(views(panels()["validation"])[1])
    starts = {}
    require(len(data) == len(KEYS), "Missing controls")
    for item, (seed, cell) in zip(data, KEYS, strict=True):
        d, rows = item["design"], item["rows"]
        require((d["seed"], d["cell"], d["mode"], d["fork"]) == (seed, cell, "repeat", "main")
                and d["parameters"] == 30451712 and d["device"] == "cuda"
                and d["initial"] == starts.setdefault(seed, d["initial"]) == rows[0]["model"]
                and d["validation"] == expected and d["order"] == digest(indices(seed, False, 1))
                and d["practice"] == "6ef2c455201889f6df60d616f7674b8461b8f2a16242cf3e839b362bf25010e6",
                "Changed copy design")
        require(item["restart"]["split"] == 1 and item["restart"]["step"] == 2
                and [r["step"] for r in rows] == [0, 32, 96] and item["setup_s"] > 0, "Wrong trajectory")
        for i, r in enumerate(rows):
            check_eval(r, 48, 1)
            require(r["probe_s"] > 0 and r["train_s"] >= 0 and r["peak"] > 0, "Missing measurement")
            if i:
                for key, score in (("correct", "exact"), ("groups", "groups")):
                    t = r["change"][key]
                    require(rows[i-1]["stages"][-1][score] == t["retained"]+t["lost"]
                            and r["stages"][-1][score] == t["retained"]+t["gained"]
                            and min(t.values()) >= 0 and sum(t.values()) <= 48, "Incorrect transition")
        require(item["valid"] == controls(rows[-1]), "Wrong control verdict")
    require(len(set(starts.values())) == len(SEEDS), "Duplicate seeds")
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path)
    p.add_argument("--result", type=Path, default=PUBLIC)
    args = p.parse_args()
    if args.source:
        data = aggregate(args.source)
        with args.result.open("x") as f:
            json.dump(data, f, allow_nan=False, separators=(",", ":"))
            f.write("\n")
    for a in verify(json.loads(args.result.read_bytes())):
        rows = a["rows"]
        print(a["design"]["seed"], a["design"]["cell"], a["valid"],
              [r["stages"][-1]["groups"] for r in rows], round(sum(r["train_s"] for r in rows), 2),
              round(a["setup_s"]+sum(r["train_s"]+r["probe_s"] for r in rows), 2))
