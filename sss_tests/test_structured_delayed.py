import unittest

from tools.residual.audit_structured_delayed import first, milestones


class Milestones(unittest.TestCase):
    def test_crossing_requires_confirmation(self):
        rows = [{"step": n, "fit": fit} for n, fit in enumerate((84, 100, 7, 99, 96))]
        self.assertEqual(first(rows, lambda r: r["fit"] >= 95), 1)
        self.assertEqual(first(rows, lambda r: r["fit"] >= 95, 2), 3)
        self.assertIsNone(first(rows, lambda r: r["fit"] >= 95, 3))
        with self.assertRaises(ValueError):
            first(rows, bool, 0)

    def test_fit_before_transfer_and_controls(self):
        def score(step, fit, exact, groups, wrong=0):
            return dict(step=step, fit=fit, exact=exact, groups=groups,
                        controls={"blind": {"groups": 0}, "permuted": {"groups": wrong}})

        rows = [score(768, 729, 4, 0), score(1536, 730, 8, 0),
                score(3072, 760, 33, 24), score(6144, 760, 42, 36)]
        self.assertEqual(milestones(rows), {
            "first_group": 3072, "first_fit": 1536, "sustained_fit": 1536,
            "first_transfer": 3072, "sustained_transfer": 3072,
            "high_fit_low_validation": 1536, "delayed_candidate": 3072,
        })
        self.assertIsNone(milestones(rows[:-1])["delayed_candidate"])
        rows[2] = score(3072, 760, 33, 24, 22)
        self.assertIsNone(milestones(rows)["delayed_candidate"])
        rows[2] = score(3072, 760, 33, 24, 21)
        self.assertEqual(milestones(rows)["delayed_candidate"], 3072)
        rows[1]["exact"] = 9
        self.assertIsNone(milestones(rows)["delayed_candidate"])

    def test_published_continuations_and_chart(self):
        from xml.etree import ElementTree
        from tools.residual.audit_structured_delayed import ROOT, audit, verify
        from tools.residual.plot_structured_delayed import render
        runs = audit()
        from sss.records import file_sha256
        self.assertEqual(file_sha256(ROOT/"runs.jsonl"),
                         "25ab5af4b41e770a3bc6299b4368f732c6b318561d50645b9f2329b26c5faef4")
        self.assertEqual([d["rows"][3]["fit"] for d in runs], [83]*4)
        self.assertEqual(runs[0]["milestones"]["first_fit"], 12288)
        self.assertEqual(runs[1]["milestones"]["sustained_fit"], 9216)
        self.assertEqual([d["rows"][-1]["fit"] for d in runs[:2]], [761, 733])
        self.assertEqual([d["rows"][-1]["trace_groups"] for d in runs[:2]], [48, 0])
        self.assertTrue(all(r["groups"] == 0 for d in runs[:2] for r in d["rows"]))
        chart = render(runs)
        self.assertEqual(chart, (ROOT/"learning.svg").read_text())
        self.assertEqual(ElementTree.fromstring(chart).tag, "{http://www.w3.org/2000/svg}svg")
        for key, bad in (("model", "wrong"), ("fit", 12), ("trace_groups", 1)):
            old = runs[2]["rows"][3][key]
            runs[2]["rows"][3][key] = bad
            with self.assertRaises(ValueError):
                verify(runs)
            runs[2]["rows"][3][key] = old
        with self.assertRaises(ValueError):
            verify(runs[:2])
        runs[1]["rows"][-1]["controls"]["blind"]["groups"] = 1
        with self.assertRaisesRegex(ValueError, "control"):
            verify(runs)
