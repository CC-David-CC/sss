import unittest
from sss.suites.ascii_school.pointer_value import (
    allocation,
    stopping,
    change,
    verify,
    value,
)
from sss.suites.ascii_school.pointer_steps import encoded, walk
from sss.suites.ascii_school.chat import END_TURN


def fixture():
    rows = []
    for j, (uid, (x, mask), depth) in enumerate(encoded("fixed", 0)):
        table = x[9:15].decode()
        key = chr(x[mask.index(1) - 3])
        path = walk(table, key)
        correct = [ord(path[-1]), END_TURN]
        observations = {}
        for mode in ("1", "2", "3", "4", "5", "adaptive"):
            exact = mode == "adaptive" or (int(mode) + j) % 2 == 1
            observations[mode] = dict(
                output=correct if exact else [0, 0],
                logp=[-0.5, -0.01],
                top=0.8,
                path=path if mode == "adaptive" else "",
            )
        rows.append(
            dict(
                uid=uid,
                table=table,
                key=key,
                oracle=path,
                expected=correct,
                observations=observations,
            )
        )
    return rows


class Value(unittest.TestCase):
    def test_hop_conservation(self):
        f = fixture()
        z = stopping(f)
        self.assertEqual(
            (z["complete_path"], z["timely_right"], z["address_right"], z["stop_seen"]),
            (216, 216, 216, 216),
        )
        before = next(r for r in f if len(r["oracle"]) == 1)
        before["observations"]["adaptive"]["path"] = "ABC"
        b = stopping(f)
        self.assertEqual(
            (b["forced_right"], b["timely_right"], b["extra"], b["stop_right"]),
            (1, 215, 2, 215),
        )
        after = next(r for r in f if len(r["oracle"]) == 3)
        after["observations"]["adaptive"]["path"] = "a"
        b = stopping(f)
        self.assertEqual(
            (b["early_right"], b["missing"], b["continue_seen"], b["continue_right"]),
            (1, 2, 215, 214),
        )
        self.assertEqual(change(f, "1", "2")["gained"], 108)
        self.assertEqual(change(f, "1", "2")["lost"], 108)

    def test_policy_contrast(self):
        f = fixture()
        summary = dict(
            exact=216,
            nll=0.255,
            first=216,
            early=0,
            late=0,
            on_time=216,
            joint=216,
            timeout=0,
        )
        scores = value(f, "fixed", 0, 3, dict(adaptive=summary))
        self.assertEqual(scores["moves"][0]["all"]["net"], 0)
        self.assertEqual(scores["moves"][0]["continue"]["n"], 144)
        self.assertEqual(scores["moves"][1]["prior_exit"]["n"], 72)
        self.assertEqual(scores["policies"]["adaptive"]["normalized"], 100)
        self.assertEqual(scores["policies"]["1"]["normalized"], 0)
        self.assertEqual(
            scores["policies"]["adaptive"]["baselines"]["ignore_key"]["reference"], 0.5
        )

    def test_matched_random_depth(self):
        f = fixture()
        # Perfect knowledge only at each item's assigned depth.
        for r in f:
            for k in range(1, 4):
                r["observations"][str(k)]["output"] = (
                    r["expected"] if len(r["oracle"]) == k else [0, 0]
                )
        a = allocation(f)
        self.assertEqual((a["passes"], a["expected_correct"]), (432, 72))
        self.assertAlmostEqual(a["effect"]["mean"], 2 / 3)
        with self.assertRaises(ValueError):
            allocation(f[:-1])

    def test_timed_mistakes(self):
        f = fixture()
        cases = [r for r in f if len(r["oracle"]) == 2][:4]
        a, b, c, d = [r["observations"]["adaptive"] for r in cases]
        a["path"] = ("A" if a["path"][0] != "A" else "B") + a["path"][1]
        b["path"] = b["path"][0] + ("a" if b["path"][-1] != "a" else "b")
        for v in (a, b, c):
            v["output"] = [0, 0]
        d["output"] = [d["output"][0], 0]
        z = stopping(f)
        self.assertEqual(z["timely_wrong"], 4)
        self.assertEqual(
            [z[k + "_error"] for k in ("address", "terminal", "readout", "delimiter")],
            [1, 1, 1, 1],
        )

    def test_negative(self):
        for key, val in [
            ("uid", "wrong"),
            ("oracle", "x"),
            ("expected", [0, 1]),
            ("observations", {}),
        ]:
            f = fixture()
            f[1][key] = val
            with self.assertRaises(ValueError):
                verify(f, "fixed", 0, 3)
        f = fixture()
        f[12]["observations"]["adaptive"]["path"] = "B"
        with self.assertRaises(ValueError):
            verify(f, "fixed", 0, 3)
        with self.assertRaises(ValueError):
            verify(f[:-1], "fixed", 0, 3)
