import unittest

from tools.residual.reader_substeps_long import milestones, without_changes


class DelayedFieldTransfer(unittest.TestCase):
    @staticmethod
    def series():
        # Good practice fit at the second observation. Fresh performance
        # rises at the third. Retention is observable only at the fourth.
        return [(12288+3072*i, 1353, 535 if i < 3 else 965,
                 0 if i == 1 else 535 if i <= 3 else 965, 0 if i <= 3 else 949)
                for i in range(1, 13)]

    def test_sustained_delayed_gain_requires_complete_history(self):
        rows = self.series()
        self.assertEqual(milestones(rows[:1]), (None, None, None))
        self.assertEqual(milestones(rows[:-1]), (18432, 24576, None))
        self.assertEqual(milestones(rows), (18432, 24576, True))
        rows[7] = (36864, 1424, 965, 965, 948)
        self.assertEqual(milestones(rows), (18432, 24576, False))

    def test_initial_high_transfer_cannot_be_relabelled_as_delayed(self):
        rows = self.series()
        rows[0] = (15360, 1353, 536, 0, 0)
        self.assertEqual(milestones(rows), (18432, 24576, False))
        rows = self.series()
        rows[0] = (15360, 1352, 535, 0, 0)
        self.assertEqual(milestones(rows), (21504, 24576, False))
        self.assertEqual(milestones([(s, 1352, n, k, r) for s, _, n, k, r in rows]),
                         (None, 24576, False))

    def test_missing_observations_and_impossible_retention(self):
        rows = self.series()
        for changed in (rows[1:], rows + rows[-1:], [*rows[:2], (21504, 1424, 965, 536, 0)]):
            with self.assertRaises(ValueError):
                milestones(changed)

    def test_replay_removes_only_transition_metadata(self):
        row = dict(tasks=[dict(change=dict(lost=0), membership=dict(strict=42), changed=3)])
        self.assertEqual(without_changes(row), dict(tasks=[dict(membership=dict(strict=42), changed=3)]))
        self.assertIn("change", row["tasks"][0])

class MeasuredFields(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools.residual.reader_substeps_long import load
        cls.records = load(15360)

    def test_three_histories_and_full_tables(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_long import ROOT, report
        self.assertEqual(file_sha256(ROOT/"p4-15360.jsonl"),
                         "c3587abebdd44e897a471054e6b3f763d51022451616a3e02c122a4ee6181f81")
        for seed, hit in zip((7612, 7613, 7614), (7, 2, 64), strict=True):
            row = self.records[seed][0]["rows"][0]
            conflict = row["scores"]["fresh"]["selection"]["conflict"]
            self.assertEqual(conflict["membership"], dict(n=1072, strict=hit))
            self.assertEqual(conflict["change"], dict(retained=0, lost=0, gained=hit))
        body = (ROOT/"P4-FIELDS.md").read_text()
        for section in report(self.records).values():
            self.assertIn(section, body)

    def test_new_digest_cannot_hide_changed_parent_or_field(self):
        from copy import deepcopy
        from sss.records import digest
        from tools.residual.reader_substeps_long import address, verify

        earlier = address()[7612][-1]
        for kind in ("anchor", "fields", "order", "parent", "boundary", "turnover"):
            run = deepcopy(self.records[7612][0])
            if kind == "boundary":
                run["boundary"]["fresh"]["fields"]["30"]["stages"][0]["margin"] += 1
            elif kind == "turnover":
                run["rows"][0]["scores"]["fresh"]["selection"]["conflict"]["change"]["lost"] += 1
            else:
                run["design"][kind] = "wrong"
            run["archive"]["aggregate"] = digest({k: v for k, v in run.items() if k != "archive"})
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                verify(run, earlier, 7612, 12288)
