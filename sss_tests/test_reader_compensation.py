import unittest

from sss.suites.ascii_school.reader_compensation import panel
from sss.suites.ascii_school.structured_replication import fingerprint
from tools.residual.reader_compensation import differences, summarize


class Compensation(unittest.TestCase):
    def test_panel(self):
        groups = panel()
        self.assertEqual(len(groups), 48)
        self.assertEqual(fingerprint(groups), "26e0e7f055bea0d77aad59b53534a8036667efa91a8d2282bd98ee050be7c778")

    def test_dependence_and_return(self):
        ok, failed = [1]*48, [0]*48
        ordinary = dict(sham=ok, four=failed, six=ok, both=failed)
        adapted = dict(sham=failed, four=ok, six=failed, both=failed)
        result = summarize(dict(sham=ordinary, four=adapted), True)
        self.assertEqual(result["effects"]["primary"], dict(delta=48, low=48, high=48))
        self.assertEqual(result["effects"]["restoration_cost"]["delta"], 96)
        self.assertTrue(all(result["leads"].values()))
        self.assertFalse(any(summarize(dict(sham=ordinary, four=adapted), False)["leads"].values()))
        self.assertFalse(summarize(dict(sham=ordinary, four=ordinary), True)["eligible"])

    def test_matching_cancels_shared_failures(self):
        ok, partial = [1]*48, [0, 1]*24
        same = dict(sham=ok, four=ok, six=partial, both=partial)
        result = summarize(dict(sham=same, four=same), True)
        self.assertEqual(result["effects"]["primary"], dict(delta=0, low=0, high=0))
        self.assertFalse(any(result["leads"].values()))
        with self.assertRaises(ValueError):
            differences(dict(sham=same, four=dict(same, both=[1]*47)))

    def test_aggregate_audit(self):
        from tools.residual.reader_compensation import verify_summary
        ok, partial = [1]*48, [0, 1]*24
        same = dict(sham=ok, four=ok, six=partial, both=partial)
        result = summarize(dict(sham=same, four=same), True)
        verify_summary(result, result["counts"], True)
        with self.assertRaises(ValueError):
            verify_summary(result, result["counts"], False)
        result["effects"]["primary"]["delta"] += 1
        with self.assertRaises(ValueError):
            verify_summary(result, result["counts"], True)
