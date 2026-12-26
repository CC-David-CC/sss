"""Check the offline intervention design on the existing table oracle only."""

from collections import Counter
import unittest

from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_compose import KEYS, PAYLOAD, PROGRAMS, functions, views


class BridgeDesign(unittest.TestCase):
    def test_matched_wrong_and_nuisance(self):
        for pairs in tables().values():
            for pair in pairs:
                maps = functions(pair[0])
                for program in PROGRAMS:
                    actual, wrong = Counter(), Counter()
                    for k in KEYS:
                        intermediate = {}
                        for view, r in views(pair, k, program).items():
                            a, b = r.ops
                            i, _ = r.trace()
                            z = r.table[i][-1]-PAYLOAD
                            self.assertEqual(z, maps[a][r.key])
                            w = (z+1) % len(KEYS)
                            self.assertEqual(maps[b][z]+PAYLOAD, r.answer())
                            self.assertNotEqual(maps[b][w]+PAYLOAD, r.answer())
                            actual[view, z] += 1
                            wrong[view, w] += 1
                            intermediate[view] = z
                        for view in ("order", "alternative", "second"):
                            self.assertEqual(intermediate[view], intermediate["original"])
                        for view in ("key", "first"):
                            self.assertNotEqual(intermediate[view], intermediate["original"])
                    self.assertEqual(actual, wrong)
                    self.assertEqual(len(actual), 6*len(KEYS))
                    self.assertEqual(set(actual.values()), {1})
