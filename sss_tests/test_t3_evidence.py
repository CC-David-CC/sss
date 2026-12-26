import unittest
from copy import deepcopy

from tools.residual.audit_t3_lookup import audit, check_probe


class Evidence(unittest.TestCase):
    def test_paired_runs_and_endpoint_linkage(self):
        runs, data = audit()
        self.assertEqual(sum(len(r["rounds"]) for r in runs), 96)
        self.assertEqual([r["rounds"][-1]["exact"] for r in runs], [0, 59, 3, 74, 1, 72])
        probe = deepcopy(data["heldout"][0])
        with self.assertRaises(ValueError):
            check_probe(probe, runs[1], "heldout")
        probe["results"]["plain"]["passes"][0]["edits"]["order"].update(flips=18, both=1)
        with self.assertRaises(ValueError):
            check_probe(probe, runs[0], "heldout")
