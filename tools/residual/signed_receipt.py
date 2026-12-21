"""Bind private replays to historical scores. Publish aggregate fields only."""

import argparse
import json
from pathlib import Path

from sss import signed
from sss.records import file_sha256
from sss.suites.ascii_school.pointer_report import ARMS, SPLITS, collect
from sss.suites.ascii_school.pointer_value import value, by_table
from sss.suites.ascii_school.residual_report import HASH, read, require

REFERENCE = (
    Path(__file__).resolve().parents[2] / "docs/residual/fixture-v1/learned-loops.json"
)
PRIOR = "5e71a6c46698678e33e82f0968e6b510421eee04446d151f104042c60d39ccff"
SCHEDULE = {4201: (4, 12, 24), 4202: (24,), 4203: (24,)}


def conditions(lab):
    return [
        (v["labels"], v["fresh_digest"], v["train"]["selection"], v["tokens"])
        for v in lab["arms"]["base"]["rows"]
    ]


def paired(studies):
    require(set(studies) == set(SCHEDULE), "Incomplete seed set")
    parent = studies[4201]
    configs = []
    endpoints = set()
    for s, lab in studies.items():
        require(
            lab["study"] == parent["study"]
            and [a["round"] for a in lab["audits"]] == list(SCHEDULE[s])
            and conditions(lab) == conditions(parent)
            and len(conditions(lab)) == 24,
            "Paired schedule changed",
        )
        for arm in ARMS:
            record = lab["arms"][arm]
            c = record["config"]
            expected = dict(
                parent["arms"][arm]["config"],
                seed=s,
                initial=lab["arms"]["base"]["config"]["initial"],
            )
            require(
                c == expected and HASH.fullmatch(c["initial"]), "Changed training setup"
            )
            require(len(record["rows"]) == 24, "Partial history")
            endpoints.add(lab["audits"][-1]["arms"][arm]["checkpoint"])
        configs.append(lab["arms"]["base"]["config"]["initial"])
    require(
        len(set(configs)) == 3 and len(endpoints) == 9, "Repeated seed or checkpoint"
    )


def score_round(src, lab):
    require(
        src["schema"] == "pointer-observations-v1" and len(src["runs"]) == 3,
        "Observation schema",
    )
    n = src["runs"][0]["round"]
    audit = next((r for r in lab["audits"] if r["round"] == n), None)
    require(audit and audit["manifest"] == src["manifest"], "Unknown snapshot")
    out = {}
    groups = {}
    for raw in src["runs"]:
        arm = raw["config"]["arm"]
        require(arm in ARMS and arm not in out and raw["round"] == n, "Wrong arm")
        saved = lab["arms"][arm]
        row = saved["rows"][n - 1]
        receipt = audit["arms"][arm]
        require(
            raw["checkpoint"] == receipt["checkpoint"]
            and raw["candidate"] == row["train"]["candidate_sha256"]
            and all(raw["config"][k] == v for k, v in saved["config"].items()),
            "Observation binding",
        )
        t = saved["config"]["T"]
        parts = {}
        for split in SPLITS:
            index = 0 if split == "fixed" else n - 1
            scores = value(raw[split], split, index, t, row[split])
            require(
                scores["panel"]
                == (
                    saved["config"]["fixed"]
                    if split == "fixed"
                    else row["fresh_digest"]
                ),
                "Different panel",
            )
            policy = "adaptive" if t > 1 else "1"
            groups[arm, split] = by_table(raw[split], policy)
            if t > 1:
                j = scores["policies"][policy]["judgment"]
                require(
                    j["path_answer"] == receipt[split]["path_and_answer"]
                    and j["complete_path"] == receipt[split]["path_correct"],
                    "Path changed",
                )
            parts[split] = scores
        out[arm] = dict(checkpoint=receipt["checkpoint"], **parts)
    paired_effect = {}
    for split in SPLITS:
        x, y = groups["inner3", split], groups["full3", split]
        require(x.keys() == y.keys(), "Graphs changed")
        paired_effect[split] = signed.clustered([x[k] - y[k] for k in x])
    return dict(
        round=n, arms=out, inner_minus_full=paired_effect, manifest=src["manifest"]
    )


def export(private):
    require(file_sha256(REFERENCE) == PRIOR, "Existing publication changed")
    original = read(REFERENCE)
    studies = {4201: original}
    for s in (4202, 4203):
        studies[s] = collect([read(private / f"pointer-r24-v1-{s}.json")])
    paired(studies)
    result = dict(
        version=signed.VERSION,
        original=PRIOR,
        replicas={s: studies[s] for s in (4202, 4203)},
        reports={},
    )
    for s, rounds in SCHEDULE.items():
        lab = studies[s]
        scores = []
        for n in rounds:
            path = private / f"observed-{s}-{n}.json"
            pin = file_sha256(path)
            report = score_round(read(path), lab)
            require(
                report["round"] == n and file_sha256(path) == pin,
                "Changing or wrong receipt",
            )
            scores.append(dict(source=pin, **report))
            print(s, n, "reconciled", flush=True)
        result["reports"][s] = scores
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("private", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    result = export(a.private)
    require(not a.output.exists() and not a.output.is_symlink(), "New report required")
    temp = a.output.with_suffix(".pending")
    with temp.open("x") as f:
        json.dump(result, f, allow_nan=False, separators=(",", ":"))
        f.write("\n")
    temp.rename(a.output)
    print(file_sha256(a.output))


if __name__ == "__main__":
    main()
