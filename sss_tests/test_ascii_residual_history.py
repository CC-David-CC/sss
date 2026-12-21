import unittest
from pathlib import Path

from sss.suites.ascii_school.residual_history import effects, import_history


class History(unittest.TestCase):
    def test_pinned(self):
        h = import_history(Path(__file__).parents[1] / "docs/benchmarks")
        self.assertEqual(
            (len(h["matrix"]), h["rounds"], h["skills"]), (51, 1467, 30807)
        )
        self.assertEqual(
            h["lookup"]["reuse"],
            {"tables": 288, "constant": 255, "correct_initial": 206, "all_six": 0},
        )
        self.assertEqual([r["seed"] for r in h["cycles"] if r["metrics"]], [4201, 4202])
        self.assertEqual(len(h["cycles"][-1]["missing"]), 4)
        self.assertTrue(
            all(r["actual_per_step"] is None for r in h["schedule"].values())
        )

    def test_phase_contrast(self):
        e = effects(
            dict(
                zip(
                    (
                        "eighth",
                        "step-low-first",
                        "step-high-first",
                        "big-fixed",
                        "big-low",
                        "big-high",
                    ),
                    (1, 4, 6, 7, 8, 11),
                )
            )
        )
        self.assertEqual(e["batch"], 6)
        self.assertEqual(e["interaction"], 1)
        self.assertEqual(e["low32"], 3)
        self.assertEqual(e["high48"], 4)
