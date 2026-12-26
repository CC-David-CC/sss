"""Reconcile the six T3 continuations with the frozen r16 and development evidence."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from sss.session_lessons import SKILL, VERSION, choices, panel, reference
from sss.suites.ascii_school.levels import catalog, validation
from sss.suites.ascii_school.residual_report import require
from .audit_t3_lookup import check_probe, check_training
from .t3_continuation import anchors, observe
from .t3_receipt import SEEDS, paired, read, reconcile, reduce_probe


ORDER = [(s, k) for s in SEEDS for k in (2, 3)]


def check_identity(row, run, field):
    require((row["seed"], row["k"], row["round"], row["step"]) ==
            (run["seed"], run["depth"]["backward"], 32, 2048)
            and row[field] == run["rounds"][-1]["candidate"]
            and row["checkpoint"] == run["checkpoint"], "Wrong continuation endpoint")


def check_session(row, run, choice):
    check_identity(row, run, "model")
    cases = panel()
    mode = "forced-A-or-B" if choice else "ascii-t3-causal-argmax-through-stop"
    panel_id = digest(choices()) if choice else digest([e.identity for e in cases])
    require(row["skill"] == SKILL and row["version"] == VERSION+("-choice" if choice else "")
            and row["split"] == "development" and row["mode"] == mode and row["panel_id"] == panel_id
            and row["mastery_established"] is False and row["weights_updated"] is False,
            "Unexpected session panel or mode")

    def counts(item, n):
        require(item["planned"] == n and item["unavailable"] == 0
                and 0 <= item["passed"] == n-item["failed"] <= n, "Missing session coverage")

    counts(row, 32 if choice else 12)
    if choice:
        require(row["groups"] == 8 and 0 <= row["ties"] <= row["failed"]
                and 0 <= row["both_orders_and_verdicts"] <= row["both_verdicts"] <= 8
                and 2*row["both_verdicts"]+2*row["both_orders_and_verdicts"] <= row["passed"]
                and row["passed"] <= 24+row["both_orders_and_verdicts"],
                "Impossible verdict groups")
    else:
        counts(row["abstain"], sum(reference(e) == "-" for e in cases))
        counts(row["extract"], sum(reference(e) != "-" for e in cases))
        gates = row["gates"]
        require(set(gates) == {e.gate for e in cases}, "Missing session gate")
        for gate, totals in gates.items():
            counts(totals, sum(e.gate == gate for e in cases))
        require(sum(x["passed"] for x in gates.values()) == row["passed"]
                == row["extract"]["passed"]+row["abstain"]["passed"], "Wrong plan total")


def check_retention(run, retention, sizes):
    fields = ("new_kept", "new_lost", "persistent", "recovered", "late", "lost_since_start")
    require(set(retention) == set(fields), "Incomplete retention")
    for item in retention.values():
        require(set(item["skills"]) == set(sizes) and min(item["skills"].values()) >= 0
                and item["total"] == sum(item["skills"].values()), "Wrong retention totals")
    for skill, size in sizes.items():
        a, b, c = [run["rounds"][t-1]["skills"]["ascii."+skill]["exact"] for t in (16, 24, 32)]
        keep, lost, persist, recover, late, gone = [retention[f]["skills"][skill] for f in fields]
        # The lost-since-start count includes both possible round-24 outcomes.
        require(keep+persist+recover+late == c and persist+recover+gone == a
                and 0 <= b-keep-lost-persist <= gone and a+keep+lost+late <= size,
                "Impossible retained skill counts")


def verify(block):
    prior = anchors()
    sizes = catalog()["baseline"]["by_skill"]
    pairs = {}
    rows = block["runs"]
    require(len(rows) == len(ORDER) and len({x["schedule"] for x in rows}) == 1, "Incomplete pair set")
    for row, key in zip(rows, ORDER, strict=True):
        parent = prior[key]
        require(row["parent"] == parent["checkpoint"] and len(row["rounds"]) == 16
                and (row["seed"], row["k"]) == key, "Changed continuation parent")
        run = dict(parent, checkpoint=row["checkpoint"], rounds=parent["rounds"]+row["rounds"])
        check_training(run, {"ascii."+k: v for k, v in sizes.items()}, pairs, rounds=32)
        check_retention(run, row["retention"], sizes)
        check_identity(row["lookup"], run, "candidate")
        check_probe(row["lookup"], run, "heldout")
        check_session(row["plans"], run, False)
        check_session(row["choice"], run, True)
    for name in ("plain", "declared"):
        values = [row["lookup"]["results"][name]["passes"][2]["groups"] for row in rows]
        diffs = [a-b for a, b in zip(values[::2], values[1::2], strict=True)]
        effect = block["effects"][name]
        require(effect["counts"] == diffs and abs(effect["effect"]-sum(diffs)/54) < 1e-12,
                "Unpaired replay effect")
    return block


def index_session(path):
    rows = list(map(json.loads, path.read_text().splitlines()))
    indexed = {(r["seed"], r["k"]): r for r in rows}
    require(len(rows) == len(ORDER) and set(indexed) == set(ORDER), "Missing or repeated session run")
    return indexed


def export(root, bank):
    from .depth_receipt import report

    prior = anchors()
    cases = validation(bank)
    skills = {key: skill for key, (skill, _) in cases.items()}
    plans = index_session(root / "plans-r32.jsonl")
    choices = index_session(root / "choice-r32.jsonl")
    shared, masks, rows = {}, {}, []
    for seed in SEEDS:
        runs = report(root, seed, 32, arms=((3, 2), (3, 3)), nested=True)
        for run in runs:
            k = run["depth"]["backward"]
            key = seed, k
            folder = root / str(seed) / f"t3k{k}"
            record = observe(folder, prior[key], 32, shared, skills)
            reconcile(folder, run["rounds"], cases)
            require(run["rounds"][:16] == prior[key]["rounds"], "Changed r16 evidence")
            check_identity(read(root / "copies" / f"{seed}-{k}" / "endpoint.json"), run, "candidate")
            lookup = read(root / f"t3-r32-{seed}-{k}.json")
            masks[key] = reduce_probe(lookup, run, "heldout")
            rows.append(dict(seed=seed, k=k, parent=prior[key]["checkpoint"], checkpoint=run["checkpoint"],
                             schedule=record["schedule"], rounds=run["rounds"][16:],
                             retention=record["retention"], lookup=lookup, plans=plans[key], choice=choices[key]))
    effects = {}
    for name in ("plain", "declared"):
        effects[name] = paired([[a-b for a, b in zip(masks[s, 2][name, 3], masks[s, 3][name, 3], strict=True)]
                                for s in SEEDS])
    return verify(dict(runs=rows, effects=effects))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("result", type=Path)
    parser.add_argument("--source", type=Path, nargs=2, metavar=("ROOT", "BANK"))
    args = parser.parse_args()
    if args.source:
        result = export(*args.source)
        with args.result.open("x") as out:
            json.dump(result, out, separators=(",", ":"), allow_nan=False)
            out.write("\n")
    else:
        result = verify(read(args.result))
    for row in result["runs"]:
        last = row["rounds"][-1]
        print(row["seed"], row["k"], last["exact"], last["fresh"], row["retention"]["new_kept"]["total"],
              row["plans"]["passed"], row["choice"]["passed"])
