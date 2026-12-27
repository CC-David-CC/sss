import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import batches
from tools.residual.reader_substeps_compare import interval, read


class Segments(unittest.TestCase):
    def test_mixed_exposure_cannot_use_one_combined_loss(self):
        order = batches(7613, "interleaved", 36864)
        for arch, width in (("packet", 7), ("sequence", 11)):
            sample = dict(step=27648, interval={
                "V": dict(count=768, mean=[0.]*width),
                "F": dict(count=768, mean=[0.]*width),
                "C": dict(count=1536, mean=[0.]*14),
            })
            interval(sample, order, 24576, arch)
            with self.assertRaisesRegex(ValueError, "exposure"):
                interval(sample, order, 24575, arch)
            sample["interval"]["C"]["mean"][-1] = float("nan")
            with self.assertRaisesRegex(ValueError, "metrics"):
                interval(sample, order, 24576, arch)
            del sample["interval"]["F"]
            with self.assertRaisesRegex(ValueError, "Missing task"):
                interval(sample, order, 24576, arch)

    def test_compressed_rows_match_seal(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            step = folder/"step-96.json.gz"
            row = dict(step=96, model="initial")
            step.write_bytes(gzip.compress(json.dumps(row).encode()))
            design = dict(steps=[96], composition="fixed")
            meta = folder/"run.json"
            meta.write_text(json.dumps(dict(design=design, row_digests=[digest(row)])))
            self.assertEqual(read(folder), dict(design=design, rows=[row]))
            step.write_bytes(gzip.compress(json.dumps(dict(row, model="changed")).encode()))
            with self.assertRaisesRegex(ValueError, "Invalid reading"):
                read(folder)
            meta.write_text(json.dumps(dict(design=design, rows=[row])))
            with self.assertRaisesRegex(ValueError, "Missing digest"):
                read(folder)

class FirstComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools.residual.reader_substeps_composition import load
        cls.runs = load()

    def test_parent_and_archive_cannot_be_swapped(self):
        from copy import deepcopy
        from tools.residual.reader_substeps_compare import verify
        from tools.residual.reader_substeps_field_summary import load

        parents = load()
        for key in ("boundary", "order", "parent", "composition", "initial"):
            run = deepcopy(self.runs[7612])
            run["design"][key] = "changed"
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify(run, parents[7612])
        run = deepcopy(self.runs[7612])
        run["archive"] = self.runs[7613]["archive"]
        with self.assertRaisesRegex(ValueError, "receipt"):
            verify(run, parents[7612])
        run = deepcopy(self.runs[7612])
        run["rows"][-1]["scores"]["fresh"]["native"]["cells"]["omitted"]["change"]["gained"] += 1
        with self.assertRaisesRegex(ValueError, "intersection"):
            verify(run, parents[7612])

    def test_complete_report_and_privacy(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_composition import ROOT, report

        with self.assertRaisesRegex(ValueError, "cohort"):
            report({7612: self.runs[7612]})
        text = (ROOT/"COMPOSITION.md").read_text()
        for table in report(self.runs).values():
            self.assertIn(table, text)
        pins = {
            7612: "f0916698f9caffb827760802c7e5ed77fb5583fd04589f45071a68e0d4e16c63",
            7613: "1caed885d645a51c3590484163551baa838f0e651ff36467c4e01c06d4c135b9",
            7614: "0bf214792f1959fda50b6826b6faf685ba156b2069786c9a786edd6e385c0f8e",
        }
        for seed, pin in pins.items():
            path = ROOT/f"compare-{seed}-packet-staged-36864.json"
            self.assertEqual(file_sha256(path), pin)
            raw = path.read_bytes()
            for field in (b'"groups"', b'"outputs"', b'/mnt/', b'/home/', b'hostname'):
                self.assertNotIn(field, raw)

    def test_held_out_order_is_separate_from_familiar_accuracy(self):
        for seed, counts in zip((7612, 7613, 7614), ((1727, 594, 23, 1), (164, 0, 48, 0), (144, 0, 44, 0)), strict=True):
            rows = self.runs[seed]["rows"]
            self.assertEqual([r["interval"]["C"]["count"] for r in rows], [3072]*4)
            cells = rows[-1]["scores"]["fresh"]["native"]["cells"]
            self.assertEqual(tuple(cells[k]["stages"][-1][metric] for k in ("familiar", "omitted")
                                   for metric in ("exact", "strict")), counts)
            for cell in cells.values():
                self.assertEqual(cell["change"]["retained"], 0)
                self.assertEqual(cell["change"]["gained"], cell["membership"]["strict"])
