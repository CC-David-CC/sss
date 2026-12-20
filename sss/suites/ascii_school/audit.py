"""Reconcile the local guard report with the CUDA host's per-question receipts."""

import json
import re
from collections import Counter
from pathlib import Path

from sss.guard import SkillTree
from sss.records import digest

from . import SKILLS


def require(predicate, message):
    if not predicate:
        raise ValueError(message)


def summary(run):
    """Return only public aggregate metrics, without questions, answers or case IDs."""
    run = Path(run)

    def read(name):
        return json.loads((run / name).read_bytes())

    policy = read("policy.json")
    report = read("skill-report.json")
    tree = SkillTree(policy["tree"])
    require(set(tree.leaves) == {"ascii." + k for k in SKILLS}, "Unexpected suite")
    require(
        tree.identity == report["tree_id"]
        and policy["request"]["skill_guard"]["policy_id"]
        == policy["policy_id"]
        == report["policy_id"],
        "Policy or tree mismatch",
    )
    require(report["promoted"] is False, "This host cannot promote a model")
    owners = {
        key: skill
        for skill, node in tree.leaves.items()
        for key in node["practice_lesson_ids"]
    }

    def check(folder, split, protected, expected, candidate=None):
        packet = read(folder + "/results.json")
        fingerprint = packet["candidate_sha256"]
        require(
            re.fullmatch("[0-9a-f]{64}", fingerprint)
            and packet["split"] == split
            and (candidate is None or candidate == fingerprint),
            "Wrong evaluation identity",
        )
        records = packet["records"]
        for row in records:
            require(
                type(row["labels"]) is int
                and type(row["hits"]) is int
                and 0 <= row["hits"] <= row["labels"]
                and row["labels"] > 0
                and row["passed"] is (row["hits"] == row["labels"]),
                "Incomplete token evidence",
            )
        result = tree.assess(records, split, protected)
        require(
            expected is None or result["scores"] == expected,
            "Per-question scores disagree",
        )
        return (
            fingerprint,
            result,
            sum(r["hits"] for r in records),
            sum(r["labels"] for r in records),
        )

    initial, last, _, labels = check("baseline", "validation", (), report["baseline"])
    previous = protected = set(last["passed_ids"])
    rounds = []
    for i, row in enumerate(report["rounds"]):
        receipt = read(f"round-{i}/training.json")
        selection = read(f"round-{i}-selection.json")
        ids = selection["lesson_ids"]
        focus = sorted(set(last["weak_skills"]) | set(last["regressed_skills"]))
        require(
            row["round"] == i + 1
            and row["focus_skills"] == selection["focus_skills"] == focus,
            "Incorrect focus or round",
        )
        require(
            len(ids) == len(set(ids)) == row["examples"] == receipt["examples"]
            and digest(ids) == receipt["selection"]
            and dict(Counter(owners[key] for key in ids)) == row["distribution"]
            and set(row["distribution"]) == set(tree.leaves),
            "Practice selection mismatch",
        )
        require(
            row["candidate_sha256"] == receipt["candidate_sha256"],
            "Checkpoint mismatch",
        )
        candidate, last, hits, n = check(
            f"check-{i}",
            "validation",
            protected,
            row["scores"],
            row["candidate_sha256"],
        )
        require(n == labels, "Validation length changed")
        passed = set(last["passed_ids"])
        rounds.append(
            dict(
                round=i + 1,
                exact=len(passed),
                gained=len(passed - previous),
                lost=len(previous - passed),
                protected_lost=len(last["regressed_ids"]),
                hits=hits,
                labels=n,
                practice_digest=receipt["selection"],
                steps=receipt["steps"],
                training_tokens=receipt["tokens"],
                training_targets=receipt["labels"],
                train_seconds=round(receipt["seconds"], 3),
                peak_bytes=receipt["peak_bytes"],
                candidate=candidate,
            )
        )
        previous = passed
        if not last["regressed_ids"]:
            protected = protected | passed
    require(
        rounds
        and sorted(protected) == report["protected_pass_ids"]
        and report["final_scores"] == last["scores"]
        and sum(v["steps"] for v in rounds) == report["training_steps"]
        and sum(v["examples"] for v in report["rounds"]) == report["total_examples"],
        "Inconsistent totals",
    )
    if last["qualified"]:
        _, original, _, _ = check("blind-original", "blind", (), None, initial)
        _, end, _, _ = check(
            "blind-candidate",
            "blind",
            original["passed_ids"],
            report["blind_scores"],
            candidate,
        )
        state = "qualified" if end["qualified"] else "blind_failed"
    else:
        require(
            report["blind_scores"] is None
            and all(
                not (run / name).exists()
                for name in ("blind-original", "blind-candidate")
            ),
            "Premature blind grading",
        )
        state = "round_budget_exhausted"
    require(
        state == report["state"] and report["qualified"] is (state == "qualified"),
        "Inconsistent outcome",
    )
    return dict(
        tree_id=tree.identity,
        policy_id=policy["policy_id"],
        state=state,
        initial=initial,
        validation_cases=len(tree.rows("validation")),
        initial_correct=sum(s["passed"] for s in report["baseline"].values()),
        lessons=report["total_examples"],
        steps=report["training_steps"],
        rounds=rounds,
        by_skill={k: v["passed"] for k, v in sorted(last["scores"].items())},
    )
