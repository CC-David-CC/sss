import unittest
from pathlib import Path

from sss.suites.ascii_school.residual_report import read
from tools.residual.path_receipt import ARMS, config_for, same_training, verify_pairs


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.runs = read(
            Path(__file__).resolve().parents[1]
            / "docs/residual/fixture-v1/first-audit-v1.json"
        )["runs"]
        self.config = self.runs[0]["config"]
        self.proof = {
            k: self.config[v]
            for k, v in [("checkpoint", "parent"), ("records", "source")]
        }

    def test_require_pairs(self):
        verify_pairs(self.runs[:4], ARMS)
        for rows in [self.runs[1:5], self.runs[:3], self.runs[:3] + [self.runs[1]]]:
            with self.assertRaises(ValueError):
                verify_pairs(rows, ARMS)
        self.runs[0]["matching"] = "wrong"
        with self.assertRaises(ValueError):
            verify_pairs(self.runs[:4], ARMS)

    def test_state_and_identity(self):
        same_training(self.runs[0], self.runs[0])
        for key in ("candidate", "answer_digest", "state"):
            copy = {
                **self.runs[0],
                "rounds": [{**r, key: "wrong"} for r in self.runs[0]["rounds"]],
            }
            with self.assertRaises(ValueError):
                same_training(self.runs[0], copy)

    def test_rate_treatment(self):
        config = {
            **self.config,
            "version": "q1-transfer-v2",
            "q2_rule": None,
            "rate": 0.00055,
            "diagnostic": "paired fresh whole answers at round 258",
        }
        self.assertEqual(config_for(config, 4201, "stay-full-q4", self.proof), "stay")
        for label in (
            "stay-quarter-q4",
            "stay-full-q8",
            "stay",
            "jump-full-q4",
            "other",
        ):
            with self.assertRaises(ValueError):
                config_for(config, 4201, label, self.proof)
