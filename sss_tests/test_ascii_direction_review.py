import json
import unittest
from copy import deepcopy
from pathlib import Path

from sss.suites.ascii_school.direction_review import directional


class DirectionEvidence(unittest.TestCase):
    def test_panels(self):
        base = Path(__file__).parents[1] / "docs/residual/fixture-v1"
        study = json.loads((base / "directions-jvp.json").read_bytes())
        models = json.loads((base / "p4.json").read_bytes())
        self.assertEqual(len(directional(study, models)), 3)
        for field, value in (
            ("basis_bytes", 8),
            ("rank", 7),
            ("max_error", 2),
            ("recovered", 10),
            ("method", "constant"),
        ):
            copy = deepcopy(study)
            copy[0]["records"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                directional(copy, models)
