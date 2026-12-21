import unittest

from .carry_speed import DOC, read, report


class Timing(unittest.TestCase):
    def test_restart(self):
        p = read(DOC.parent / "transfer-272/stage-4201-ladder-272.json")["rounds"][-1]
        runs = []
        logs = {}
        for arm in ("off", "fp32"):
            rows = []
            for n in [273, 274]:
                row = dict(
                    p,
                    round=n,
                    seconds=p["seconds"] + 10 * (n - 272),
                    tokens=p["tokens"] + 100 * (n - 272),
                    inputs="sample",
                )
                logs[f"4201-{arm}", n] = (20, [row])
                rows.append(row)
            runs.append({"arm": arm, "rows": rows, "stable": 0})
        receipt = {"seed": 4201, "end": 274, "runs": runs}
        a, b = report(receipt, logs)
        self.assertEqual(a["wall_seconds"], 40)
        self.assertEqual(b["training_seconds"], 20)
        runs[1]["rows"][1]["inputs"] = "other"
        with self.assertRaises(ValueError):
            list(report(receipt, logs))
