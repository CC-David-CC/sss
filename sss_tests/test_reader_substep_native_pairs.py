import unittest
from statistics import stdev

from tools.residual.reader_substeps_native_pairs import check_counts, joint


def marginals(chain):
    cells = []
    for i, flags in enumerate(chain):
        cell = dict(membership=dict(strict=sum(flags), n=len(flags)))
        if i:
            k = sum(a*b for a, b in zip(chain[i-1], flags, strict=True))
            cell["change"] = dict(retained=k, lost=sum(chain[i-1])-k, gained=sum(flags)-k)
        cells.append(cell)
    return cells


class PairedNative(unittest.TestCase):
    def setUp(self):
        def mask(*hits):
            return [int(i in hits) for i in range(36)]

        self.a = [mask(0, 3), mask(0, 1, 2, 3, 14), mask(0, 1, 2, 14, 30)]
        self.b = [mask(0, 1, 2), mask(0, 13, 14, 15), mask(0, 13, 14, 15, 31)]
        self.result = joint(self.a, self.b, 12)

    def test_recovery_and_never_acquired_are_distinct(self):
        self.assertEqual(self.result, dict(shared=2, left=2, right=2, neither=30,
                                           left_new=3, right_new=3, wins=1, losses=1, squares=8))
        sd = check_counts(self.result, marginals(self.a), marginals(self.b), 36, 12)
        self.assertAlmostEqual(sd, stdev([2, -2, 0]))

    def test_impossible_crossings_are_rejected(self):
        for patch in (dict(squares=1), dict(shared=3), dict(wins=3),
                      dict(left_new=1), dict(right_new=4), dict(losses=True), dict(extra=0)):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                check_counts(dict(self.result, **patch), marginals(self.a), marginals(self.b), 36, 12)

    def test_invalid_mask_and_incomplete_table(self):
        with self.assertRaisesRegex(ValueError, "Partial table"):
            joint(self.a, self.b, 36)
        self.b[2][0] = 2
        with self.assertRaisesRegex(ValueError, "mask"):
            joint(self.a, self.b, 12)


class StagedEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        from tools.residual.reader_substeps_fields import ROOT
        from tools.residual.reader_substeps_switch import load

        cls.record = json.loads((ROOT/"native-pairs.json").read_bytes())
        cls.arms = load(49152)
        cls.body = (ROOT/"STAGED-PAIR.md").read_text()

    def test_endpoints_and_overlap(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_fields import ROOT
        from tools.residual.reader_substeps_native_pairs import audit

        for seed, pin in zip((7612, 7613, 7614), (
            "d52db4d5ccf7e97e894975e9702d1c95dab1f64475bd7452bf88c5ae1c4e7f72",
            "70b334f208c5d0d03790f2d8e8db115ab6baeb4859bc3b74e782351b2b5f5d02",
            "bc4b0639544c5b087f31a0545f65115c65191ee744a1da9e0732965f1d78967e",
        ), strict=True):
            self.assertEqual(file_sha256(ROOT/f"compare-{seed}-sequence-staged-49152.json"), pin)
        self.assertEqual(file_sha256(ROOT/"native-pairs.json"),
                         "79080f6fc3d6ff760eaafb9dd32a64dd2d644964f8c23f3e0197949114766800")
        table = audit(self.record)
        self.assertIn(table, self.body)
        self.assertIn("|7612|fresh|familiar|273|276|29|1150|549|302|47|0|1|2.80|", table)
        self.assertIn("|7614|fresh|familiar|0|0|29|1699|0|29|0|25|23|0.74|", table)
        for seed in self.record.values():
            for panel in ("fresh", "validation"):
                self.assertEqual(seed["counts"][panel]["omitted"]["neither"], 576)

    def test_report_and_stalls(self):
        from tools.residual.reader_substeps_switch import diagnosis, report

        for text in report(self.arms, 49152).values():
            self.assertEqual(self.body.count(text), 1)
        gates = diagnosis(self.arms)
        self.assertIn(gates, self.body)
        self.assertIn("|7613|sequence|317|166|540|202|True|False|", gates)
        self.assertIn("|7612|packet|2302|1727|2288|1693|False|True|", gates)
        with self.assertRaisesRegex(ValueError, "Mismatched arm"):
            report(self.arms)

    def test_changed_parent_or_direction(self):
        from copy import deepcopy
        from tools.residual.reader_substeps_native_pairs import comparison

        left, right = (self.arms[a][7612][1:] for a in ("packet", "sequence"))
        with self.assertRaisesRegex(ValueError, "Different endpoints"):
            comparison(right, left, self.record["7612"])
        changed = deepcopy(left)
        changed[-1]["design"]["parent"] = "00"*32
        with self.assertRaisesRegex(ValueError, "Broken link"):
            comparison(changed, right, self.record["7612"])
