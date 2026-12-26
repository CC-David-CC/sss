import json
import unittest

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_commands import EXAMPLES, PRACTICE, SEEDS
from sss.suites.ascii_school.reader_dependence import TASKS, enabled, masks, targets
from tools.residual.reader_dependence import PARENT, audit, mapping, policies


class Dependence(unittest.TestCase):
    def test_swaps(self):
        self.assertEqual(mapping("other"), {"00": "00", "01": "10", "10": "01", "11": "11"})
        self.assertEqual([enabled(task, (1, 1)) for task in TASKS], [(1, 1)]*3+[(0, 0)])
        self.assertEqual(masks("other")[0], ((0, 72), (72, 0)))
        for task in TASKS:
            self.assertEqual(policies(task)["ideal"], targets(task, EXAMPLES))
        self.assertEqual(targets("either", PRACTICE), targets("different", PRACTICE))
        self.assertEqual(sum(x == y for x, y in zip(targets("either", EXAMPLES)[432:],
                                                     targets("different", EXAMPLES)[432:])), 36)

    def test_reversal_and_identification(self):
        path = PARENT.with_name("dependence1.json")
        self.assertEqual(file_sha256(path), "0ce88615ee82b41130104e6cd01279578a1f55e9d179deca2062678a4dd5e187")
        data = json.loads(path.read_bytes())
        self.assertNotIn("private_tables", data)
        runs = audit(data)
        for seed in SEEDS:
            for task in ("own", "other"):
                perfect = digest(policies(task)["ideal"])
                for name in (task, "discovered", "patch"):
                    z = runs[seed, task, name]["rows"][-1]
                    self.assertEqual((z["practice"], z["withheld"], z["decisions"]), (432, 144, perfect))
                for name in ("swapped", "joint", "wrong", "closed", "blind", "shift"):
                    pin = runs[seed, task, name]["rows"][-1]["decisions"]
                    self.assertFalse(any(r["strict"] for r in data["grid"][task][pin]))
            self.assertEqual(runs[seed, "different", "joint"]["rows"][-1]["withheld"], 0)
        runs[7641, "own", "patch"]["rows"][-1]["model"] = "0"*64
        with self.assertRaises(ValueError):
            audit(data)
