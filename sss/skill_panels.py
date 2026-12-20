"""Partition large research validation panels using unmodified frozen SkillTrees."""

from collections import defaultdict
from .guard import SkillTree
from .records import digest


def partition(leaves, contract):
    batches = []
    cases = 0
    batch = []
    for leaf in sorted(leaves, key=lambda x: x["id"]):
        n = len(leaf["validation"]) + len(leaf["blind"])
        if n > 2048:
            raise ValueError("A single leaf exceeds the frozen case limit")
        if batch and (cases + n > 2048 or len(batch) == 127):
            batches.append(batch)
            cases = 0
            batch = []
        batch.append(leaf)
        cases += n
    if batch:
        batches.append(batch)
    trees = []
    for i, group in enumerate(batches):
        root = dict(
            id=f"panel.{i}",
            parent=None,
            title=f"Panel {i}",
            minimum_accuracy=1,
            practice_lesson_ids=[],
            validation=[],
            blind=[],
        )
        trees.append(
            SkillTree(
                dict(
                    schema=1,
                    model_contract_id=contract,
                    nodes=[root] + [dict(leaf, parent=root["id"]) for leaf in group],
                )
            )
        )
    return Panels(trees)


class Panels:
    def __init__(self, trees):
        self.trees = tuple(trees)
        if len({t.document["model_contract_id"] for t in self.trees}) != 1:
            raise ValueError("Expected nonempty panels on one model contract")
        nodes = set()
        cases = set()
        practice = set()
        for tree in self.trees:
            tree.assert_frozen()
            lessons = {
                k for leaf in tree.leaves.values() for k in leaf["practice_lesson_ids"]
            }
            if (
                nodes.intersection(tree.nodes)
                or cases.intersection(tree.cases)
                or practice & lessons
            ):
                raise ValueError("Duplicate node, frozen prompt or lesson across trees")
            nodes.update(tree.nodes)
            cases.update(tree.cases)
            practice.update(lessons)
        self.identity = digest([t.identity for t in self.trees])

    def validation(self, records, protected=()):
        if digest([t.identity for t in self.trees]) != self.identity:
            raise ValueError("Panel membership changed")
        owners = {
            v["id"]: i for i, t in enumerate(self.trees) for v in t.rows("validation")
        }
        protected = set(protected)
        if not protected <= owners.keys():
            raise ValueError("Foreign protected result")
        grouped = defaultdict(list)
        for row in records:
            if row["id"] not in owners:
                raise ValueError("Unknown validation result")
            grouped[owners[row["id"]]].append(row)
        results = [
            t.assess(grouped[i], "validation", protected.intersection(t.cases))
            for i, t in enumerate(self.trees)
        ]
        return dict(
            panel_id=self.identity,
            scores={k: v for r in results for k, v in r["scores"].items()},
            passed_ids=sorted(k for r in results for k in r["passed_ids"]),
            regressed_ids=sorted(k for r in results for k in r["regressed_ids"]),
            meets_validation=all(r["qualified"] for r in results),
        )
