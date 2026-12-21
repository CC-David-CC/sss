import unittest

from tools.residual.q3_compare import pair


class ReplayGate(unittest.TestCase):
    def test_controls(self):
        ref = {
            "inputs": "a",
            "trace": {"first": "x", "step_observation_seconds": 1},
            "candidate": "a",
            "passed": [1],
            "fresh": [1],
            "familiar": [2],
        }
        pair(ref, dict(ref, trace={"first": "x", "step_observation_seconds": 9}), True)
        for key in ("candidate", "passed", "fresh", "familiar"):
            altered = {**ref, key: "other"}
            with self.assertRaises(ValueError):
                pair(ref, altered, True)
            pair(ref, altered, False)
        for control in (False, True):
            for altered in (dict(ref, inputs="other"), dict(ref, trace={"first": "y"})):
                with self.assertRaises(ValueError):
                    pair(ref, altered, control)
