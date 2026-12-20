import unittest
from sss.suites.ascii_school.width_report import compare, SKILLS


class WidthReport(unittest.TestCase):
    def test_matching(self):
        ref = dict(
            candidate="ok",
            round=256,
            validation_loss=1.0,
            skills={"ascii." + k: 1 for k in SKILLS},
        )
        doc = dict(
            candidate="ok",
            round=256,
            results=[
                dict(
                    bits=b,
                    bytes=121931776 if b == 32 else 34816 + 30474240 * (b + 1) // 8,
                    loss=1.0,
                    skills=dict.fromkeys(SKILLS, 1),
                    gained_skills=dict.fromkeys(SKILLS, 0),
                    lost_skills=dict.fromkeys(SKILLS, 0),
                    exact=21,
                    gained=0,
                    lost=0,
                )
                for b in [32, *range(1, 9)]
            ],
        )
        self.assertEqual(len(list(compare(doc, ref, 4201))), 189)
        doc["results"][4]["lost_skills"]["copy"] = 1
        doc["results"][4]["lost"] = 1
        with self.assertRaises(ValueError):
            list(compare(doc, ref, 4201))
