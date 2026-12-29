"""Cross-check the aggregate export with the known, moving REHEARSE fixture."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sss_tests.test_reader_keep_tables import counts, fixture, pick
from tools.residual.reader_keep_effects import AFTER, LENGTH
from tools.residual.reader_keep_summary import BRANCHES, SPLITS, TOTALS, emit, summarize


def forks(prior):
    ans = deepcopy(prior)
    for r in ans.values():
        for arm, old in r["arms"].items():
            rows = old["rows"][-LENGTH:]
            for t, row in zip(AFTER, rows, strict=True):
                row["assisted"] = {p: dict(to_ab=dict(exact=9, strict=3))
                                   for p in SPLITS} if t in (0, AFTER[-1]) else {}
            r["arms"][arm] = {b: dict(rows=deepcopy(rows)) for b in BRANCHES}
        for name in ("histories", "cohistories"):
            for row in r[name]:
                row["counts"] = counts(row["counts"])
    return ans


class Summary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = fixture()
        cls.now = forks(cls.old)
        cls.out = summarize(cls.old, cls.now)

    def test_every_comparison(self):
        self.assertEqual({k: len(rows) for k, rows in self.out.items()}, TOTALS)
        for v in self.out["readings"]:
            self.assertEqual(v["step"], 73728+v["elapsed"])
            self.assertEqual(v["path"]+v["b_only_failed"]+v["a_only_failed"]+v["both_failed"], 96)
            self.assertEqual(v["familiar"], v["AA"]+v["AB"]+v["BB"])
            renaming = (9, 3) if v["elapsed"] in (0, 3072) else (None, None)
            self.assertEqual((v["renamed"], v["renamed_strict"]), renaming)
        r = pick(self.out["gates"], arm="target", interface="native", decision="current")
        self.assertEqual(r["result"], "no_common_sign")

    def test_changed_ordinary_read(self):
        bad = deepcopy(self.now)
        row = bad[7612]["arms"]["target"]["on"]["rows"][-1]
        row["native"]["fresh"]["AA"].update(exact=90, strict=90)
        with self.assertRaisesRegex(ValueError, "paired membership"):
            summarize(self.old, bad)

    def test_uncharged_extra_assistance_rejected(self):
        bad = deepcopy(self.now)
        rows = bad[7614]["arms"]["swap"]["off"]["rows"]
        rows[1]["assisted"] = rows[0]["assisted"]
        with self.assertRaisesRegex(ValueError, "assistance"):
            summarize(self.old, bad)

    def test_missing_rename_cannot_look_like_an_untested_offset(self):
        bad = deepcopy(self.now)
        del bad[7612]["arms"]["sham"]["on"]["rows"][0]["assisted"]["fresh"]["to_ab"]["strict"]
        with self.assertRaisesRegex(ValueError, "assisted reading"):
            summarize(self.old, bad)

    def test_unpaired_clock_rejected(self):
        bad = deepcopy(self.now)
        bad[7614]["arms"]["swap"]["on"]["rows"][2]["offset"] += 1
        with self.assertRaisesRegex(ValueError, "clock"):
            summarize(self.old, bad)

    def test_export_integrity(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            emit(self.out, True, root)
            emit(self.out, False, root)
            with self.assertRaisesRegex(ValueError, "Existing"):
                emit(self.out, True, root)
            p = root/"keep-progress.csv"
            p.write_bytes(p.read_bytes()+b"\n")
            with self.assertRaisesRegex(ValueError, "Different keep-progress"):
                emit(self.out, False, root)

    def test_existing_link_blocks_all_outputs(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            alias = root/"keep-readings.csv"
            alias.symlink_to(root/"absent")
            with self.assertRaisesRegex(ValueError, "Existing"):
                emit(self.out, True, root)
            self.assertEqual(list(root.iterdir()), [alias])
