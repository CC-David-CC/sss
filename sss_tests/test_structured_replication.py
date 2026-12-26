import unittest

from tools.residual.audit_structured_replication import behavior, difference, paired, verify


class ReplicationAudit(unittest.TestCase):
    def test_common_resampling(self):
        self.assertEqual(difference([1]*96, [0]*96), [1]*96)
        with self.assertRaisesRegex(ValueError, "family"):
            difference([1]*96, [0]*95)
        self.assertEqual(paired([[1]*96]*3), dict(counts=[96]*3, total=288, low=288, high=288))
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            verify({}, [])

    def test_impossible_pairs(self):
        score = dict(count=96, unique=12, exact=96, stop=96, groups=96,
                     edits=dict(needed=dict(both=96, correct=96, flips=96),
                                ids=dict(both=96, correct=96, flips=0)),
                     common=dict(complete=96, families=96, exact=288, total=288,
                                 relevant=dict(both=96, flips=96), nuisance=dict(both=96, flips=0)))
        behavior(score, 96, True)
        score["edits"]["ids"]["flips"] = 1
        with self.assertRaisesRegex(ValueError, "Impossible"):
            behavior(score, 96, True)
