import unittest

from tools.residual.structured_extension import STEPS, check_one, order, parents


class AnchoredPair(unittest.TestCase):
    def test_1024_epoch_replay(self):
        self.assertEqual(len(STEPS), 28)
        self.assertEqual(STEPS[-2:], (92160, 98304))
        expected = order()
        self.assertEqual(expected, "db8de97dad783695544061e10413f132be78cd9411f6592f535f9ea39e75e2cc")
        for parent in parents():
            self.assertEqual(tuple(r["step"] for r in parent["rows"]), STEPS[:20])
            with self.assertRaisesRegex(ValueError, "Wrong replay"):
                check_one(dict(parent, receipt={}, parent=None), parent, expected)

    def test_archived_pair(self):
        import json
        from sss.records import file_sha256
        from tools.residual.structured_extension import BASE, verify

        path = BASE.with_name("extended.json")
        self.assertEqual(file_sha256(path), "0bdd3aad7e39913e19e71c27b82d8fdeaaab9f94b73207a0bf23a0460d369595")
        data = verify(json.loads(path.read_bytes()))
        self.assertEqual(data["paired"]["neither"], 48)
        a, b = data["runs"]
        self.assertEqual([run["rows"][-1]["exact"] for run in (a, b)], [3, 2])
        for run in (a, b):
            self.assertEqual(run["rows"][-1]["fit"], 768)
            self.assertTrue(all(row["groups"] == 0 for row in run["rows"]))
        a["receipt"], b["receipt"] = b["receipt"], a["receipt"]
        with self.assertRaisesRegex(ValueError, "Endpoint mismatch"):
            verify(data)
