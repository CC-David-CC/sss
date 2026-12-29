"""Branch evidence controls and coverage checks, entirely offline."""

from copy import deepcopy
from unittest import TestCase

from sss.adapters.branch_trajectory import audit
from tools.residual.search_30m import ROOT, search


def event(i, parent, cc, **updates):
    usage = dict(requests=1, cc=cc, input_tokens=12, reused_tokens=6, accepted=3)
    row = dict(id=i, parent=parent, model=0, imports=[], usage=usage, access="text",
               status="complete", pending=False, seconds=0.5, reserved=128)
    return {**row, **updates}


def fixture():
    return dict(schema="workflows.branch.v1", events=[
        event(1, 0, 10),
        event(2, 1, 5),
        event(3, 1, 6),
        event(4, 2, 1, imports=[3], model=1),
        event(5, 0, 23),
        event(6, 0, 1),
        event(7, 0, 0, status="cancelled", pending=True, usage={}),
        event(8, 7, 0, status="blocked", usage={}, seconds=None),
        event(9, 0, 2, status="failed"),
    ])


class BranchEvidence(TestCase):
    def test_shared_ancestry_and_unverified_shortcuts(self):
        trace = fixture()
        self.assertEqual(audit(trace)["cheapest_verified"], [])
        result = audit(trace, {4: True, 5: True, 6: False})
        self.assertEqual(result["verified_path_cc"], {4: 22, 5: 23})
        self.assertEqual(result["cheapest_verified"], [4])
        self.assertEqual(result["unchecked"], 3)
        self.assertEqual(result["rejected"], 1)
        self.assertEqual(result["settled"]["cc"], 48)
        self.assertEqual(result["pending_receipts"], 1)
        self.assertEqual(result["depth"], 3)
        self.assertEqual(result["model_switches_below_anchor"], 1)
        trace["events"][2]["usage"]["cc"] += 2
        self.assertEqual(audit(trace, {4: True, 5: True})["cheapest_verified"], [5])

    def test_ties_abstention_and_infrastructure_failures(self):
        trace = fixture()
        self.assertEqual(audit(trace, {6: False})["cheapest_verified"], [])
        trace["events"][4]["usage"]["cc"] = 22
        self.assertEqual(audit(trace, {4: True, 5: True})["cheapest_verified"], [4, 5])
        for label in ({7: True}, {8: False}, {9: False}, {10: True}, {1: 1}, {True: True}):
            with self.assertRaises(ValueError):
                audit(trace, label)

    def test_reject_extra_text_bad_links_and_impossible_usage(self):
        trace = fixture()
        for patch in (dict(id=True), dict(prompt="extra"), dict(imports=[1, 1]),
                      dict(parent=7), dict(imports=[3]), dict(imports=[0]),
                      dict(usage={}), dict(pending=True), dict(reserved=1),
                      dict(seconds=float("nan")), dict(model=False)):
            sample = deepcopy(trace)
            sample["events"][2].update(patch)
            with self.assertRaises(ValueError):
                audit(sample)
        for patch in (dict(cc=False), dict(requests=0), dict(reused_tokens=13), dict(cc=-1)):
            sample = deepcopy(trace)
            sample["events"][0]["usage"].update(patch)
            with self.assertRaises(ValueError):
                audit(sample)

    def test_1000_step_chain_without_recursion(self):
        trace = dict(schema="workflows.branch.v1", events=[event(i, i-1, 1) for i in range(1, 1001)])
        self.assertEqual(audit(trace, {1000: True})["verified_path_cc"], {1000: 1000})

    def test_coverage_and_search(self):
        rows = list(search())
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        for row in rows:
            self.assertTrue(row["tests"], row)
            for path in [row["report"], row["generator"], *row["tests"]]:
                self.assertTrue((ROOT / path).is_file(), path)
        self.assertEqual([r["id"] for r in search(["READER", "circuit"], "protocol")], ["circuits"])
        self.assertEqual(list(search(["circuit"], "measurements")), [])
        self.assertCountEqual(
            [r["id"] for r in search(["packet", "dialogue"])],
            ["dialogue", "arithmetic-probe", "number-mix"],
        )
