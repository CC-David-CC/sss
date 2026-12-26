from copy import deepcopy
import unittest

from sss.evidence_controls import score_groups
from sss.suites.ascii_school.equality_controls import (
    YES, NO, RELEVANT, NUISANCE, controls, panel, parse, score,
)
from sss.suites.ascii_school.levels import catalog
from tools.residual.audit_equality_controls import audit, validate


class PairedEvidence(unittest.TestCase):
    def test_interventions_have_the_declared_effect(self):
        dev = panel("development")
        self.assertEqual(len(dev), 12)
        self.assertEqual(dev, panel("development"))
        for i, group in enumerate(dev):
            pairs = list(map(parse, group))
            self.assertEqual([x == y for x, y in pairs], [True, False, True, False])
            self.assertEqual([j for j, (x, y) in enumerate(zip(*pairs[1])) if x != y], [i % 6])
            for a, b in RELEVANT + NUISANCE:
                self.assertEqual(sum(x != y for x, y in zip(group[a], group[b], strict=True)),
                                 1 if (a, b) in RELEVANT else 2)
        with self.assertRaises(ValueError):
            panel("blind")

    def test_both_control_directions(self):
        result = controls()
        self.assertEqual(result["oracle"], result["learned_table"])
        self.assertEqual(result["constant"]["exact"], 24)
        self.assertEqual(result["left_only"]["distinct"], 2)
        self.assertEqual(result["permuted_right"]["constant"], 12)
        self.assertEqual(result["inverted"]["relevant"], dict(pairs=48, flips=48, both=0))
        self.assertEqual(score(panel("development"), [[YES, NO, YES, NO]]*12)["complete"], 12)

    def test_missing_or_mislabelled_rows(self):
        groups = [["a", "b", "a"]]
        for a, b in (([(0, 2)], [(0, 1)]), ([(0, 1), (1, 0)], [(0, 2)]),
                     ([(0, 3)], [(0, 2)]), ([(0, 1)], [])):
            with self.assertRaises(ValueError):
                score_groups(groups, groups, relevant=a, nuisance=b)
        with self.assertRaises(ValueError):
            score_groups([None], groups, relevant=[(0, 1)], nuisance=[(0, 2)])
        for out in ([], [["a", "b"]], [["a", None, "a"]], [None]):
            with self.assertRaises(ValueError):
                score_groups(groups, out, relevant=[(0, 1)], nuisance=[(0, 2)])

    def test_fixed_public_development_receipts(self):
        branch = next(b for b in catalog()["branches"] if b["id"] == "t3-equal-v1")
        self.assertEqual((branch["unit"], branch["size"]), ("development families", 12))
        rows = audit()
        self.assertEqual(len(rows), 9)
        for field in ("panel", "candidate", "checkpoint"):
            bad = deepcopy(rows)
            bad[0][field] = "altered"
            with self.assertRaises(ValueError):
                validate(bad)
        with self.assertRaises(ValueError):
            validate(rows[:-1])
        bad = deepcopy(rows)
        bad[0]["generated"]["complete"] = 12
        with self.assertRaises(ValueError):
            validate(bad)
