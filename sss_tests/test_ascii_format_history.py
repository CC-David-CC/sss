import unittest
from copy import deepcopy

from sss.suites.ascii_school import SKILLS

from tools.residual.replay_formats import FORMATS, GGML, check, summarize


class FormatHistory(unittest.TestCase):
    def test_pairs(self):
        skills = {k: 1 for k in SKILLS}
        obj = {
            "seed": 4201,
            "round": 1,
            "candidate": "a" * 64,
            "schedule": "constant",
            "ggml": GGML,
            "scores": {
                k: {
                    "bytes": v,
                    "exact": len(SKILLS),
                    "skills": skills,
                    "lost": 0,
                    "gained": 0,
                    "loss": 2,
                }
                for k, v in FORMATS.items()
            },
        }

        def read(o):
            return check(o, 4201, 1, "a" * 64, skills)

        self.assertEqual(len(read(obj)), 6)
        with self.assertRaises(ValueError):
            list(summarize(read(obj)))
        for field, bad in (
            ("bytes", 10),
            ("exact", 0),
            ("lost", 1),
            ("loss", float("nan")),
        ):
            item = deepcopy(obj)
            item["scores"]["q4_k"][field] = bad
            with self.assertRaises(ValueError):
                read(item)
        with self.assertRaises(ValueError):
            read(obj | {"candidate": "b" * 64})
