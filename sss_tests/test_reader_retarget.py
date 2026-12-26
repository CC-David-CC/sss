import unittest

from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_recovery import fresh
from sss.suites.ascii_school.reader_retarget import ARMS, cases, panel


class Retarget(unittest.TestCase):
    def test_fresh_recombinations(self):
        practice, validation = fresh()
        seen = {topology(x.rows) for x in practice}
        seen.update(topology(x.rows) for g in validation for x in g.values())
        groups = panel()
        from sss.suites.ascii_school.structured_replication import fingerprint
        self.assertEqual(fingerprint(groups), "ff39ffdabb93b894387476a1593938860084c0438f7739957433ec2e3831b571")
        self.assertEqual(len(set(ARMS)), 16)
        self.assertEqual(len(groups), 48)
        for group in groups:
            keys = {topology(x.rows) for x in group.values()}
            self.assertTrue(keys.isdisjoint(seen))
            seen.update(keys)
        items = cases(groups)
        self.assertEqual(len(items), 768)
        for i, x in enumerate(items):
            other = items[i ^ 3]
            target = items[i ^ 2]
            self.assertEqual(target.query, x.query)
            self.assertEqual(target.rows, other.rows)
            self.assertNotIn(target.value, (x.value, other.value))
            self.assertEqual(target.value, items[i ^ 6].value)
            self.assertEqual(other.rows[x.support()][-1], target.value)
            self.assertNotEqual(x.support(), other.support())

    def test_locations(self):
        from tools.residual.reader_retarget import locations
        row = dict(current=700, previous=705, collisions=10, ordered=650, unordered=651, complete=30)
        locations(row)
        for change in (dict(ordered=635), dict(previous=711), dict(collisions=5), dict(complete=41),
                       dict(unordered=715)):
            with self.assertRaises(ValueError):
                locations(row | change)

    def test_pair_must_improve_over_single_and_offset(self):
        from sss.suites.ascii_school.reader_retarget import comparisons
        from tools.residual.reader_retarget import assess

        def outcome(eligible, **extra):
            groups = {k: 0 for k in ARMS}
            groups.update(pair=48, helper_dual=46, native_single=44, **extra)
            changes = {}
            for a, b in comparisons():
                x, y = groups[a], groups[b]
                changes[a+"-"+b] = dict(delta=x-y, low=x-y, high=x-y, retained=min(x, y),
                                         gained=max(x-y, 0), lost=max(y-x, 0))
            return assess({k: dict(groups=v) for k, v in groups.items()}, changes, eligible)

        self.assertTrue(outcome(True)["helper_dual"])
        self.assertTrue(outcome(True)["native_single"])
        self.assertFalse(any(outcome(False).values()))
        for bad in (dict(helper_single=44), dict(helper_offset=45), dict(placebo=46)):
            self.assertFalse(outcome(True, **bad)["helper_dual"])

    def test_two_address_replication(self):
        import json
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_retarget import check, fingerprint, references

        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/retarget1.json"
        self.assertEqual(file_sha256(path), "269b66b0104e967719e1731db21aaa7eeeff7cd2e5b3110837228517792a3c92")
        refs = [r for r in references() if r["cell"].startswith("packet")]
        self.assertEqual(len(refs), 4)
        pin = fingerprint(panel())
        for row, ref in zip(json.loads(path.read_bytes()), refs, strict=True):
            passed = check(row, ref, pin)
            self.assertEqual(row["locations"]["helper"]["ordered"], 768)
            self.assertEqual(passed["helper_dual"], row["mode"] == "repeat")
            self.assertFalse(passed["native_dual"])
            self.assertEqual(passed["native_single"], row["cell"] == "packet_route")
            self.assertEqual(passed["helper_single"], passed["native_single"])
            if not passed["eligible"]:
                self.assertFalse(any(item["groups"] for item in row["scores"].values()))
