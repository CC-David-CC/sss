"""Check public matched scratch curves and regenerated free-lookup panel identities."""

import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.levels import catalog
from sss.suites.ascii_school.residual_report import require
from sss.suites.ascii_school.t3_lookup import CASES, lookup_panel
from .t3_receipt import SEEDS


ROOT = Path(__file__).resolve().parents[2] / "docs/residual/t3-lookup-v1"


def check_probe(data, run, split):
    require((data["seed"], data["k"]) == (run["seed"], run["depth"]["backward"])
            and data["candidate"] == run["rounds"][-1]["candidate"]
            and data["checkpoint"] == run["checkpoint"] and data["split"] == split
            and set(data["results"]) == {"plain", "declared"}, "Mismatched endpoint")
    n = 6 if split == "validation" else 18
    for name, panel in data["results"].items():
        rows = lookup_panel(split, name == "declared")
        require(len(panel["passes"]) == 3 and panel["panel"] == digest([list(t) for t, _ in rows]),
                "Panel mismatch")
        for p in panel["passes"]:
            require("mask" not in p and p["count"] == n and set(p["edits"]) == set(CASES[1:])
                    and 0 <= p["groups"] <= p["correct"] <= p["first"] <= n
                    and 0 <= p["calls"] <= n-p["first"], "Invalid outcome")
            for k, e in p["edits"].items():
                relevant = k in ("key", "needed")
                bound = e["flips"] if relevant else n-e["flips"]
                require(0 <= e["flips"] <= n and 0 <= e["correct"] <= n
                        and p["groups"] <= e["both"] <= min(p["correct"], e["correct"], bound)
                        and (not relevant or 0 <= e["directional"] <= n), "Invalid contrast")


def check_training(run, sizes, pairs, *, rounds=16):
    require(run["depth"]["forward"] == 3 and run["depth"]["precision"] == "fp32"
            and len(run["rounds"]) == rounds, "Wrong treatment")
    old = None
    for i, row in enumerate(run["rounds"], 1):
        key = run["seed"], i
        pair = run["initial"], row["paired"], row["tokens"]
        require(pairs.setdefault(key, pair) == pair and i == row["round"] and not row["qualified"],
                "Unpaired observation")
        skills = row["skills"]
        require({k: v["frozen"] for k, v in skills.items()} == sizes, "Coverage mismatch")
        for k in ("exact", "retained", "gained", "lost", "familiar", "fresh"):
            require(sum(x[k] for x in skills.values()) == row[k], "Incorrect total")
        for name, x in skills.items():
            require(0 <= x["retained"] <= x["exact"] <= sizes[name]
                    and x["retained"] + x["gained"] == x["exact"]
                    and 0 <= x["fresh"] <= x["total"] == 8 and 0 <= x["familiar"] <= 8,
                    "Invalid skill outcome")
            if old:
                require(x["retained"] + x["lost"] == old[name]["exact"]
                        and x["familiar_retained"] + x["familiar_lost"] == old[name]["familiar"],
                        "Invalid turnover")
        old = skills


def audit(root=ROOT):
    data = json.loads((root / "summary.json").read_text())
    runs = list(map(json.loads, (root / "curves.jsonl").read_text().splitlines()))
    expected = [(s, k) for s in SEEDS for k in (1, 3)]
    require([(r["seed"], r["depth"]["backward"]) for r in runs] == expected, "Incomplete run set")
    sizes = {"ascii."+k: v for k, v in catalog()["baseline"]["by_skill"].items()}
    check_probe(data["validation"], runs[1], "validation")
    pairs = {}
    for run, result in zip(runs, data["heldout"], strict=True):
        check_probe(result, run, "heldout")
        check_training(run, sizes, pairs)
    for name in ("plain", "declared"):
        counts = [r["results"][name]["passes"][2]["groups"] for r in data["heldout"]]
        diff = [b-a for a, b in zip(counts[::2], counts[1::2], strict=True)]
        effect = data["effects"][name]
        require(effect["counts"] == diff and abs(effect["effect"] - sum(diff)/54) < 1e-12,
                "Incorrect paired effect")
    return runs, data


if __name__ == "__main__":
    runs, data = audit()
    print(len(runs), "runs", sum(len(r["rounds"]) for r in runs), "rounds", data["effects"])
