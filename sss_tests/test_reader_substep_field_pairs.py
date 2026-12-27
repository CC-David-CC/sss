import unittest
from unittest.mock import MagicMock
import json

from sss.records import digest
from tools.residual.reader_substeps import CONFLICTS
from tools.residual.reader_substeps_field_pairs import PANELS, intersect, read_mask, reconcile, turnover


class FieldOverlap(unittest.TestCase):
    def test_equal_totals_can_hide_replacement(self):
        first = intersect([1, 1, 0, 0], [1, 0, 1, 0], 4)
        last = intersect([0, 1, 1, 0], [0, 1, 0, 1], 4)
        self.assertEqual(reconcile(turnover(first, last), 1, 1, 4), (0, 1, 1, 2, 0))
        with self.assertRaisesRegex(ValueError, "Impossible"):
            reconcile(turnover(first, last), 1, 1, 1)

    def test_bad_mask_or_extra_fields(self):
        for row in ([True], [2], [0, 1]):
            with self.assertRaisesRegex(ValueError, "flags"):
                intersect([1], row, 1)
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            reconcile(dict(retained=1, lost=0, gained=0, groups=[1]), 1, 1, 1)

    def test_sealed_source_matches_before_reduction(self):
        def panel(item):
            return {p: dict(selection=dict(conflict=item(CONFLICTS[p]))) for p in PANELS}

        path = MagicMock()
        before = panel(lambda n: dict(groups=[1]*n))
        after = panel(lambda n: dict(groups=[0]*n))
        row = dict(step=24576, scores=after)
        raw = dict(design=dict(start=21504), boundary=before, rows=[row])
        old = dict(step=21504, scores=before)
        public = dict(design=raw["design"], boundary=panel(lambda n: dict(membership=dict(n=n, strict=n))),
                      rows=[dict(step=24576, scores=panel(lambda n: dict(membership=dict(n=n, strict=0),
                                                            change=dict(retained=0, lost=n, gained=0))))])
        seal = dict(archive=dict(aggregate=digest(public)))
        path.__truediv__.return_value.read_bytes.side_effect = [
            json.dumps(s) for s in [raw, old, row]*2+[raw, dict(old, scores=after)]]
        self.assertEqual(read_mask(path, path, seal), {p: [0]*CONFLICTS[p] for p in PANELS})
        with self.assertRaisesRegex(ValueError, "sealed"):
            read_mask(path, path, dict(archive=dict(aggregate="wrong")))
        with self.assertRaisesRegex(ValueError, "Saved flags"):
            read_mask(path, path, seal)


class FieldPairEvidence(unittest.TestCase):
    def test_interim_regressions_and_counts(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_long import ROOT, load
        from tools.residual.reader_substeps_field_edits import details
        from tools.residual.reader_substeps_field_pairs import report

        self.assertEqual(file_sha256(ROOT/"p4-36864.jsonl"),
                         "6ab6be0e0f60b176feb6ab0c54c445d581c7f45c8b8c9173ef4d0e63b92ade60")
        source = ROOT/"p4-pairs-36864.json"
        self.assertEqual(file_sha256(source),
                         "9977e3942b3dbebe0b6e34edaba32c92a65f3829637d2600d8be3ef7e042d256")
        records = json.loads(source.read_bytes())
        runs = load(36864)
        body = (ROOT/"P4-36864.md").read_text()
        paired = report(runs, records)
        self.assertIn(paired, body)
        self.assertIn("|7612|fresh|436|897|365|71|532|104|461|", paired)
        for k, text in details(runs).items():
            if k in ("controls", "stages"):
                continue
            lines = text.splitlines()
            if k not in ("gates", "costs"):
                lines = lines[:2]+[s for s in lines[2:] if s.split("|")[2] == "36864"]
            self.assertIn("\n".join(lines), body)
        for chain in runs.values():
            for item in chain[-1]["rows"][0]["scores"]["fresh"]["fields"].values():
                checks = item["controls"]
                self.assertEqual(checks["solver"]["strict"], 1152)
                for name in ("blind", "identity", "constant", "shifted"):
                    self.assertEqual(checks[name]["strict"], 0)
        records["7612"]["pins"].reverse()
        with self.assertRaisesRegex(ValueError, "Different runs"):
            report(runs, records)
