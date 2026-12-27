"""Exact controls for the diagnostic power of the mixed-order questions."""

from unittest import TestCase
from unittest.mock import patch

from sss.suites.ascii_school.reader_compose import KEYS
from sss.suites.ascii_school.structured_teaching import PAYLOAD
from tools.residual.learned import shift_reference as study


def example(cycle):
    # The two maps are full cycles and have no shared edge. The payload
    # encoding is the identity here. The real panels randomize the codes.
    b = dict(zip(cycle, cycle[1:]+cycle[:1]))
    return tuple((i, 12+j, t, PAYLOAD+t) for i in KEYS
                 for j, t in enumerate(((i+1) % 12, b[i])))


COMMUTE = example(tuple((5*i) % 12 for i in KEYS))
DISTINCT = example((0, 10, 8, 3, 5, 1, 7, 11, 6, 4, 9, 2))


class ExactShift(TestCase):
    def test_all_and_no_coincidences(self):
        for order in study.MIXED:
            self.assertEqual(study.right_shift(COMMUTE, order), (0,)*12)
            offsets = study.right_shift(DISTINCT, order)
            self.assertNotIn(0, offsets)
            self.assertEqual(offsets, study.right_shift(DISTINCT[::-1], order))
        result = study.panel([((r, r[::-1]),) for r in (COMMUTE, DISTINCT)])
        for row in result.values():
            self.assertEqual(row["wrong_order_detectable"], 12)
            self.assertEqual(row["both_starting_keys"], 12)
            self.assertEqual(row["tables_with_hits"], 1)
            self.assertEqual(row["hits_per_table"], [1]+[0]*11+[1])

    def test_equal_totals_have_disjoint_hits(self):
        r = study.count([(0, 1)*6])
        self.assertEqual(r["hits"][:2], [6, 6])
        self.assertEqual(r["both_starting_keys"], 0)
        self.assertEqual(r["plus_one"], dict(retained=0, lost=6, gained=6,
                                             neither=0, changed_ending=12))

    def test_reject_incomplete_or_changed_table(self):
        for bad in (COMMUTE[:-1], COMMUTE[:-1]+COMMUTE[:1]):
            with self.assertRaises(ValueError):
                study.right_shift(bad, (1, 0))
        for wrong in (COMMUTE, DISTINCT):
            with self.assertRaises(ValueError):
                study.panel([((COMMUTE, wrong),)])
        for wrong in ((1, 1), (0,), (1, 0, 1)):
            with self.assertRaises(ValueError):
                study.right_shift(COMMUTE, wrong)

    def test_bad_inputs(self):
        for rows in ([], [(0,)], [(True,)*12], [(12,)*12]):
            with self.assertRaises(ValueError):
                study.count(rows)
        with patch.object(study, "validated_bank", side_effect=AssertionError("Unexpected access")):
            for names in ((), ("fresh", "fresh"), ("practice", "confirm")):
                with self.assertRaises(ValueError):
                    study.reference(names)

    def test_development_panels(self):
        data = study.reference()
        self.assertEqual(set(data), set(study.PANELS))
        for name, n, common, shifted, mirror in (("practice", 768, 78, 52, 63),
                                                 ("validation", 576, 51, 51, 49),
                                                 ("fresh", 576, 68, 44, 52)):
            for order, expected in (("BA", shifted), ("AB", mirror)):
                result = data[name][order]
                self.assertEqual(sum(result["hits"]), n)
                self.assertEqual(result["hits"][:2], [common, expected])
                self.assertEqual(result["wrong_order_detectable"], n-common)
                self.assertEqual(sum(result["hits_per_table"])*12, n)
                self.assertEqual(sum(result["plus_one"][k] for k in
                                     ("retained", "lost", "gained", "neither")), n)
