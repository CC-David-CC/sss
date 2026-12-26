import unittest

from sss.suites.ascii_school.dnpa_reader_report import SEEDS, summarize
from tools.residual.audit_dnpa_v4 import audit


class PartialFeedback(unittest.TestCase):
    def test_feedback_roles(self):
        e = dict(ready="first", pending="first", version=0, early=True, ready_s=1., release_s=2.,
                 feedback_s=3., end_s=4., rows=[[0]*9]*32)
        with self.assertRaises(ValueError):
            summarize(dict(execution="x", packets=[[1]], events=[e]), "x", [[1]], "ready")

    def test_paired_effects(self):
        data, summary = audit()
        for label in ("native-uniform", "native-native_shuffled", "exact-ready"):
            self.assertEqual(summary["effects"][label]["counts"], [0, 0, 0])
        self.assertEqual(summary["effects"]["edge-ready"]["counts"], [-38, -21, -3])
        uses = [data[s, "native", 192]["heldout"]["pending"]["terminal_use"] for s in SEEDS]
        self.assertEqual(uses, [383, 384, 383])
