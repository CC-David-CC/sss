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

    def test_sealed_compensation(self):
        import json
        from sss.records import file_sha256
        from tools.residual.reader_compensation import ROOT, audit
        pins = {
            "repeat": "217bcf31274af0ec6a67b7cdf0ef2788138e2cdaab627059bb5c487532b97cdd",
            "packet_route": "17be8de3e94d30d0e96b922cf6e2f4b86531fbc45f186d47914085a709adf4e1",
            "packet_baseline": "79bee6085e02a950e646843d638e4ad605eecf79063d3086e35bfccec00a21c1",
            "sequence_route": "abcb8ddd2defed172005900957a7327c85fd0f8ed6c92eece6741d0bb74b4516",
        }
        fresh = fingerprint(panel())
        for reader, seal in pins.items():
            path = ROOT/f"compensation-{reader}.json"
            parent = ROOT/f"recover-{reader}.json"
            self.assertEqual(file_sha256(path), seal)
            data = json.loads(path.read_bytes())
            audit(data, reader, json.loads(parent.read_bytes()), file_sha256(parent), fresh)
            for panel_name, s in data["summary"].items():
                self.assertEqual(s["eligible"], reader in ("packet_route", "repeat"))
                self.assertEqual(s["leads"], dict(primary=False, restoration_cost=reader == "packet_route"))
                if reader == "packet_route":
                    self.assertEqual(s["effects"]["primary"], dict(delta=-1, low=-5, high=2))
                elif reader == "repeat":
                    expected = {"new": (1, 0, 3), "recovery": (-1, -3, 0)}
                    delta, low, high = expected[panel_name]
                    self.assertEqual(s["effects"]["primary"], dict(delta=delta, low=low, high=high))
                    if panel_name == "new":
                        self.assertEqual(s["effects"]["restoration_cost"], dict(delta=0, low=0, high=0))
                        for history, left in (("sham", 44), ("four", 43)):
                            self.assertEqual(s["counts"][history], dict(sham=48, four=48, six=left, both=left))
                else:
                    self.assertFalse(any(n for h in s["counts"].values() for n in h.values()))
