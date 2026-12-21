import unittest

from .from_parent import DOC, cumulative, read


class Parent(unittest.TestCase):
    def test_known_seed(self):
        stage = read(DOC.parent / "transfer-272/stage-4201-stay-272.json")
        result = list(cumulative([[stage]]))
        self.assertEqual(result[0]["frozen_net"], 31)
        self.assertEqual(result[0]["fresh"], 92.5)
        self.assertIsNone(result[1]["per_second"])
        self.assertEqual(next(iter(cumulative([[stage], []])))["missing"], "288")
        stage["rounds"][0]["lost"] += 1
        stage["means"]["lost"] += 1 / 16
        with self.assertRaisesRegex(
            (ValueError, RuntimeError), "Wrong parent boundary"
        ):
            list(cumulative([[stage]]))
