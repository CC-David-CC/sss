import unittest

from tools.residual.schema_panel import SEEDS, SKILLS, panel


class Panel(unittest.TestCase):
    def test_coverage(self):
        official = [
            {"skill": k, "round": 1792, "seed": s, "cases": 32, "correct": 30}
            for s in SEEDS
            for k in SKILLS
        ]
        replay = [
            dict(
                r,
                end=1792,
                outcomes={"exact": 31, "other": 1},
                **{
                    k: {"unchanged": 31, "rescued": 1}
                    for k in ("opening", "schema_key", "envelope")
                },
            )
            for r in official
        ]
        row = panel(replay, official, 1792)[0]
        self.assertEqual((row["official"], row["raw"], row["envelope"]), (30, 31, 32))
        for bad in [
            replay[1:],
            replay * 2,
            [dict(replay[0], opening={"unchanged": 32})] + replay[1:],
        ]:
            with self.assertRaises(ValueError):
                panel(bad, official, 1792)
