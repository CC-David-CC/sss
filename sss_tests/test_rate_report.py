import unittest
from sss.suites.ascii_school.rate_report import rows, MODES, SKILLS


class RateCheck(unittest.TestCase):
    def test_replayed_panels(self):
        doc = dict(
            seed=4201,
            end=272,
            modes={
                mode: dict(
                    candidate="a",
                    scores={**dict.fromkeys(SKILLS, {}), "overall": {"last": 21}},
                    rounds=[
                        dict(
                            round=i,
                            selection=str(i),
                            tokens=i,
                            fresh_panel=str(i),
                            familiar_panel="a",
                            skills=dict.fromkeys(SKILLS, 1),
                            fresh_skills=dict.fromkeys(SKILLS, 1),
                            exact=21,
                            fresh=21,
                            familiar=21,
                            lost=0,
                            gained=0,
                            train_loss=1.0,
                            validation_loss=1.0,
                            fresh_loss=1.0,
                            candidate="a",
                        )
                        for i in range(257, 273)
                    ],
                )
                for mode in MODES
            },
        )
        self.assertEqual(
            [x["rate"] for x in rows(doc)],
            [0.0011, 0.00055, 0.000275, 0.0001375, 0.00006875, 0.000034375],
        )
        doc["modes"]["half"]["rounds"][3]["selection"] = "wrong"
        with self.assertRaises(ValueError):
            list(rows(doc))
