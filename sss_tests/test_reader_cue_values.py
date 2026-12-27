"""Check synthetic controls, matched parents and the nine frozen readers."""

from copy import deepcopy
import unittest

from tools.residual import reader_cue_values as report


def example(location=576):
    """Correct native answer. Incorrect alternate read always emits the foil."""
    def row(n, wrong):
        good, bad = (0, n) if wrong else (n, 0)
        return dict(n=n, exact=good, symbol=good, stop=n, foil=bad,
                    distinct=min(12, n), gained=0, lost=bad, changed=bad,
                    margin=(-1 if wrong else 1) if n else None,
                    versus_other=(-1 if wrong else 1) if n else None,
                    truth_mass=(.2 if wrong else .8) if n else None)

    def foil(k):
        return k in ("other", "weighted_other")

    def pair(a, b, swap=False):
        l, r = foil(a), foil(b)
        return dict(both=1152*int(not l and not r), left_only=1152*int(not l and r),
                    right_only=1152*int(l and not r), changed=1152*int((l != r) != swap),
                    table_win=48*int(l and not r), table_tie=48*int(l == r),
                    table_loss=48*int(not l and r))

    sizes = dict(all=1152, right=location, miss=1152-location)
    views, changes = {}, {}
    for name in report.VIEWS:
        keys, pairs = report.comparisons(name)
        counts = {key: {s: row(n, foil(key)) for s, n in sizes.items()} for key in keys}
        contrasts = {k: pair(a, b) for k, (a, b) in pairs.items()}
        attention = {s: dict.fromkeys(report.FIELDS, .1) if n else None for s, n in sizes.items()}
        views[name] = dict(n=1152, right=location, ties=0, sham_equal=1152, scores=counts,
                           attention=attention, paired=contrasts)
        if name != "original":
            changes[name] = {key: pair(key, key, name == "swap") for key in keys}
    return dict(views=views, edits=changes)


class TestValueAudit(unittest.TestCase):
    def test_completeness(self):
        self.assertEqual(len(report.ORDER), 9)
        self.assertEqual(set(report.ORDER), set(report.pins()))
        self.assertEqual(sum(len(report.enrolled(k)) for k in report.VIEWS), 20)
        self.assertEqual(len(set(report.inputs().values())), 4)
        for key in report.ORDER:
            parent = report.read(report.ROOT/report.source(*key))
            self.assertEqual(parent["checkpoint"], report.pins()[key])
            self.assertEqual(parent["design"]["census"], report.inputs()["original"])

    def test_empty_strata(self):
        for location in (0, 576, 1152):
            report.verify_views(example(location))
        row = example(1152)
        row["views"]["swap"]["scores"]["native"]["miss"]["margin"] = 0
        with self.assertRaises(ValueError):
            report.verify_views(row)

    def test_reject_corruption(self):
        good = example()
        tests = (
            ("views original sham_equal", 1151),
            ("views order n", True),
            ("views original right", 1152),
            ("views original attention all key", .2),
            ("views original attention all relation", float("nan")),
            ("views original attention miss payload", -.1),
            ("views swap scores other right exact", 1),
            ("views order scores native right truth_mass", .3),
            ("views original scores weighted_other right lost", 0),
            ("views original scores payload right foil", 1),
            ("views swap scores native miss distinct", 13),
            ("views swap scores native miss margin", 3),
            ("views swap scores native miss versus_other", float("inf")),
            ("views original scores native all changed", 1),
            ("views original paired other table_loss", 0),
            ("views original paired other_to_payload table_win", 4),
            ("views original paired weighted_relation_to_payload right_only", 1),
            ("edits swap native changed", 0),
            ("edits unrelated native changed", 1),
            ("edits order native both", 1151),
            ("edits order other", {}),
        )
        for trail, value in tests:
            new = deepcopy(good)
            keys = trail.split()
            target = new
            for part in keys[:-1]:
                target = target[part]
            target[keys[-1]] = value
            with self.subTest(path=trail), self.assertRaises(ValueError):
                report.verify_views(new)

    def test_strata_follow_original(self):
        data = example(576)
        data["views"]["swap"]["right"] = 0
        report.verify_views(data)
        del data["views"]["order"]
        with self.assertRaises(ValueError):
            report.verify_views(data)

    def test_artifacts(self):
        import csv
        import xml.etree.ElementTree as tree
        rows = {k: dict(example(0 if k[0] == 7612 else 576), eval_s=.5, elapsed_s=1., peak_B=13)
                for k in report.ORDER}
        output = report.report(rows)
        self.assertIn("1152|0|1152|", output["README.md"])
        self.assertEqual(len(output["answers.csv"].splitlines()), 433)
        self.assertEqual(len(output["pairs.csv"].splitlines()), 262)
        self.assertEqual(len(output["attention.csv"].splitlines()), 109)
        self.assertEqual(len(output["readers.csv"].splitlines()), 10)
        self.assertEqual(tree.fromstring(output["values.svg"]).get("viewBox"), "0 0 1160 720")
        scores = list(csv.DictReader(output["answers.csv"].splitlines()))
        self.assertEqual(scores[1]["truth_mass"], "")
        self.assertEqual(scores[1]["n"], "0")
        pairs = list(csv.DictReader(output["pairs.csv"].splitlines()))
        shuffled = [p for p in pairs if p["left_mode"] == "native" and p["right_mode"] == "native"
                    and p["right_view"] == "swap"]
        self.assertEqual(len(shuffled), 9)
        self.assertTrue(all(p["both"] == p["changed"] == "1152" for p in shuffled))
        rows.pop((7613, "local-latent"))
        with self.assertRaises(ValueError):
            report.report(rows)

    def test_published(self):
        folder = report.ROOT/"values-rtx-12288"
        report.run(folder, True)

    def test_provenance(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        folder = report.ROOT/"values-rtx-12288"
        record = report.read(folder/"7612-grouped-single.json")
        for key, value in (("parent", "0"*64), ("model", "0"*64), ("checkpoint", "0"*64),
                           ("schema", None), ("inputs", {}), ("seed", 7613), ("cell", "local-latent"),
                           ("eval_s", float("nan")), ("elapsed_s", -1), ("peak_B", True)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                report.check(dict(record, **{key: value}))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            parent = root/report.source(7612, "grouped-single")
            parent.parent.mkdir()
            parent.write_bytes((report.ROOT/report.source(7613, "grouped-single")).read_bytes())
            with self.assertRaises(ValueError):
                report.check(record, root)
            with self.assertRaises(ValueError):
                report.run(root, True)
            parent.write_text('{"seed":7612,"seed":7613}')
            with self.assertRaises(ValueError):
                report.read(parent)
            link = parent.with_suffix(".link")
            link.symlink_to(folder/"7612-grouped-single.json")
            with self.assertRaises(ValueError):
                report.read(link)

    def test_isolated_positive_controls(self):
        folder = report.ROOT/"values-rtx-12288"
        for seed, native, correct, other, instruction in (
            (7612, 1139, 1146, 30, 54),
            (7613, 1101, 1097, 181, 283),
            (7614, 1054, 1057, 28, 6),
        ):
            data = report.read(folder/f"{seed}-grouped-single.json")
            self.assertEqual([report.edits(data, k) for k in ("native", "payload", "other", "relation")],
                             [native, correct, other, instruction])
            self.assertTrue(all(v["sham_equal"] == 1152 for v in data["views"].values()))

    def test_grouped_edits_and_same_score_different_behavior(self):
        folder = report.ROOT/"values-rtx-12288"
        summary = {}
        for seed in (7612, 7613, 7614):
            for cell in ("local-explicit", "local-latent"):
                data = report.read(folder/f"{seed}-{cell}.json")
                self.assertTrue(all(v["sham_equal"] == 1152 for v in data["views"].values()))
                self.assertEqual([report.edits(data, k)
                                  for k in ("native", "payload", "weighted_payload")], [0, 0, 0])
                original = data["views"]["original"]
                answers = original["scores"]["native"]["all"]
                summary[seed, cell] = original["right"], answers["exact"], answers["distinct"]
        # The same number right can come from very different location scores.
        self.assertEqual(summary[7612, "local-explicit"], (115, 96, 3))
        self.assertEqual(summary[7614, "local-latent"], (745, 96, 1))
        self.assertEqual(summary[7614, "local-explicit"], (1140, 97, 2))
        self.assertEqual(sum(row[1] for row in summary.values()), 583)
