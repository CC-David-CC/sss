import unittest

from sss.records import digest
from tools.residual.stage_receipt import reconcile


class StageTests(unittest.TestCase):
    def test_reconcile(self):
        c = {"arm": "ladder"}
        lessons = list(range(2048))
        t = {
            "selection": digest(lessons),
            "steps": 64,
            "examples": 2048,
            "tokens": 130,
            "labels": 32,
        }
        panel = {i: ("skill", i == 1) for i in range(168)}
        a = {
            "row": {
                "round": 257,
                "tokens": 150,
                "retained": 1,
                "lost": 1,
                "gained": 1,
                "exact": 2,
                "fresh": 1,
                "familiar": 1,
            },
            "path": {
                "contract": digest(c),
                "bits": 2,
                "boundary": {"first": 1},
                "inputs": "masks",
            },
            "selection": lessons,
            "scores": {
                i: {"total": 35 if not i else 32, "passed": int(i < 2)}
                for i in range(21)
            },
            "passed": ["a", "b"],
            "fresh": panel,
            "familiar": panel,
        }

        def run():
            return reconcile(a, t, ["a", "c"], 20, 257, c)

        sig = run()
        for d, k, value in [
            (t, "steps", 1),
            (a["row"], "lost", 0),
            (a["path"], "bits", 3),
            (a["path"], "boundary", {}),
            (a["row"], "fresh", 2),
            (a, "selection", lessons[::-1]),
        ]:
            old = d[k]
            d[k] = value
            with self.assertRaises(ValueError):
                run()
            d[k] = old
        a["path"]["inputs"] = "changed"
        self.assertNotEqual(sig, run())
