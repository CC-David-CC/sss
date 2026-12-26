"""Verify and aggregate the one-seed development smoke only."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from random import Random

from sss.records import digest
from sss.suites.ascii_school.structured_teaching import panels, copy_group, RELEVANT, NUISANCE

CELLS = ("sequence_copy", "packet_copy", "sequence_off", "packet_off", "sequence_on", "packet_on")
ROOT = Path(__file__).resolve().parents[2] / "docs/residual/structured-teaching/smoke.json"


def turnover(old, current):
    if any(len(x) != 48 or not set(x) <= {0, 1} for x in (old, current)):
        raise ValueError("Wrong validation mask")
    both = sum(x*y for x, y in zip(old, current, strict=True))
    return dict(retained=both, gained=sum(current)-both, lost=sum(old)-both)


def aggregate(root):
    rows = []
    for cell in CELLS:
        row = json.loads((root / (cell+".json")).read_bytes())
        old = {}
        for r in row["rounds"]:
            changes = {}
            for field, score in (("correct", "exact"), ("groups", "groups")):
                mask = r.pop(field)
                if sum(mask) != r["stages"][-1][score]:
                    raise ValueError("Score mismatch")
                if field in old:
                    changes[field] = turnover(old[field], mask)
                old[field] = mask
            r["change"] = changes
        rows.append(row)
    return verify(rows)


def verify(rows):
    if [r["cell"] for r in rows] != list(CELLS) or len({r["initial"] for r in rows}) != 1:
        raise ValueError("Unmatched models")
    data = panels()
    for row in rows:
        copy = row["cell"].endswith("_copy")
        expected = {k: digest([{n: asdict(v) for n, v in (copy_group(g["original"]) if copy else g).items()}
                               for g in groups]) for k, groups in data.items()}
        if (row["panels"] != expected or row["seed"] != 7310 or row["parameters"] != 30451712
                or row["order"] != digest(Random(7310).sample(range(768), 768))
                or row["train_tokens"] != 768*(8 if copy else 100)
                or (row["restart"]["split"], row["restart"]["step"]) != (1, 2)
                or [p["step"] for p in row["rounds"]] != [0, 32, 96]):
            raise ValueError("Different protocol")
        old = None
        for r in row["rounds"]:
            if (len(r["stages"]) != 4 or r["controls"]["oracle"]["groups"] != 48
                    or r["controls"]["constant"]["groups"] or r["controls"]["dynamic_wrong"]["groups"]
                    or r["controls"]["dynamic_wrong"]["edits"]["needed"]["flips"] != 48
                    or r["negative"]["blind"]["unique"] != 1 or r["negative"]["blind"]["groups"]):
                raise ValueError("Broken control")
            for p in [*r["stages"], *r["negative"].values(), *r["controls"].values()]:
                names = {"needed", "ids"} if copy else set(RELEVANT+NUISANCE)
                if not (set(p["edits"]) == names and 0 <= p["groups"] <= p["exact"] <= p["stop"] <= 48):
                    raise ValueError("Invalid observation")
                for name, e in p["edits"].items():
                    bound = e["flips"] if name in RELEVANT else 48-e["flips"]
                    if not p["groups"] <= e["both"] <= min(bound, e["correct"], p["exact"]):
                        raise ValueError("Impossible pair")
            last = r["stages"][-1]
            for item in r["patches"].values():
                if item["exact"] != last["exact"]+item["rescued"]-item["lost"]:
                    raise ValueError("Patch mismatch")
            if old:
                for key, score in (("correct", "exact"), ("groups", "groups")):
                    c = r["change"][key]
                    if (c["retained"]+c["gained"] != last[score] or c["retained"]+c["lost"] != old[score]
                            or min(c.values()) < 0):
                        raise ValueError("Turnover mismatch")
            old = last
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path)
    p.add_argument("--result", type=Path, default=ROOT)
    args = p.parse_args()
    if args.source:
        rows = aggregate(args.source)
        with args.result.open("x") as f:
            json.dump(rows, f, separators=(",", ":"), allow_nan=False)
            f.write("\n")
    else:
        rows = verify(json.loads(args.result.read_bytes()))
    for row in rows:
        final = row["rounds"][-1]["stages"][-1]
        print(row["cell"], final["exact"], final["groups"])
