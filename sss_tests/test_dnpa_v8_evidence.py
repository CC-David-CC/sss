import unittest
from copy import deepcopy

from tools.residual.audit_dnpa_v8 import audit, check_run


class RecurrentEvidence(unittest.TestCase):
    def test_replay_and_depth_transfer(self):
        groups, summary = audit()
        self.assertEqual(len(groups), 27)
        results = summary["results"]
        self.assertEqual(summary["calibration"]["middle"], 16)
        self.assertEqual([r["groups"]["kept"] for r in results["exact"]], [71, 31, 44])
        self.assertEqual([r["groups"]["kept"] for r in results["semantic"]], [21, 4, 2])
        for arm, lost in (("exact", 72), ("semantic", 17)):
            self.assertEqual(sum(rows[-1]["heldout"]["128"]["groups_from64"]["lost"]
                                 for (_, a), rows in groups.items() if a == arm), lost)
        rows = deepcopy(groups[6201, "exact"])
        rows[1]["practice"]["calls"] //= 2
        with self.assertRaisesRegex(ValueError, "recurrent work"):
            check_run(results["exact"][0], rows, 16)
        rows = deepcopy(groups[6201, "semantic"])
        rows[-1]["heldout"]["128"]["groups_from64"]["lost"] += 1
        with self.assertRaisesRegex(ValueError, "turnover"):
            check_run(results["semantic"][0], rows, 16)
