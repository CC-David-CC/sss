import unittest

from tools.residual.stage_pairs import DOC, SEEDS, read, summarize


def fixture(s, m):
    (ref,) = [
        r
        for r in read(DOC / f"rate-{m}-v1.json")["runs"]
        if r["seed"] == s and r["treatment"] == f"{m}-quarter-q4"
    ]
    metrics = {
        "fresh": 8 + int(m == "ladder"),
        "exact": 6,
        "lost": 2,
        "gained": 2,
        "train_loss": 0.5,
        "validation_loss": 0.75,
    }
    return {
        "seed": s,
        "arm": m,
        "config": ref["config"],
        "archive": "a" * 64,
        "checkpoint": "b" * 64,
        "end": 272,
        "stable": 2,
        "means": metrics,
        "rounds": [
            dict(
                round=n, matched_inputs="d" * 64, tokens=n * 200, retained=4, **metrics
            )
            for n in range(257, 273)
        ],
    }


class StagePairs(unittest.TestCase):
    def test_partial(self):
        data = [fixture(s, m) for s in SEEDS for m in ("ladder", "stay", "jump")]
        rows = list(summarize(data[:-1], 272))
        self.assertEqual(rows[3]["fresh"], 1)
        self.assertIsNone(rows[-1]["fresh"])
        self.assertEqual(rows[-1]["pairs"], 2)
        self.assertEqual(list(summarize(data, 272))[-1]["fresh"], 1)

    def test_bad(self):
        a = fixture(4201, "stay")
        for b in [a, fixture(4201, "jump")]:
            b["rounds"][4]["matched_inputs"] = "e" * 64
            with self.assertRaises(ValueError):
                list(summarize([fixture(4201, "stay"), b], 272))
        a["rounds"].pop()
        with self.assertRaises(ValueError):
            list(summarize([a], 272))
