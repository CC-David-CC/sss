import unittest

from tools.residual.reader_substeps_extension_cost import capture, report, wall


class ExtensionClocks(unittest.TestCase):
    def setUp(self):
        self.sha = "a"*64
        self.line = f"verified 7612-packet-staged-61440 ['{self.sha}', '365806867', '16.527'] 242.3 378.6 799280640"
        self.log = f"2026-12-27T00:00:00.900000000Z\n{self.line}\n2026-12-27T00:06:29.500000000Z\n"
        self.block = dict(design=dict(seed=7612, arch="packet", schedule="staged", tokens=9830400),
                          archive=dict(sha256=self.sha, size=365806867, seconds=16.527),
                          sha256=self.sha, rows=[dict(step=61440)], elapsed=378.6)

    def test_count_overlapping_clocks_once(self):
        t = capture(self.log, 7612, 61440)
        self.assertEqual(wall(t, self.block), 388.6)
        self.assertLess(wall(t, self.block), self.block["elapsed"]+t["relay"])
        for change in (dict(seed=7613), dict(step=73728), dict(size=365806868), dict(relay=19.0),
                       dict(sha256="b"*64), dict(wall_ns=378_000_000_000), dict(raw=self.log)):
            with self.assertRaises(ValueError):
                wall(dict(t, **change), self.block)

    def test_ignore_neither_missing_nor_concurrent_runs(self):
        for log in (self.log+self.log, self.log+self.line, self.log.replace(self.line, ""),
                    self.log.replace("00:06:29", "00:00:00"), self.log.replace("7612", "7614")):
            with self.assertRaises(ValueError):
                capture(log, 7612, 61440)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            report([], [])


class MeasuredExtensionCost(unittest.TestCase):
    def test_all_six_serial_archives(self):
        import json
        from sss.records import file_sha256
        from tools.residual.reader_substeps_extension_cost import CLOCKS, HISTORY, ROOT

        self.assertEqual(file_sha256(CLOCKS), "10ff321ec151317d951554815c23c45bad2b40d0a9a2688a1f90c95624a97d4b")
        self.assertNotIn("2026-", CLOCKS.read_text())
        entries = json.loads(CLOCKS.read_bytes())
        data = json.loads(HISTORY.read_bytes())
        table = report(entries, data)
        self.assertEqual((ROOT/"EXT-73728.md").read_text().count(table), 1)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            report(list(reversed(entries)), data)


class FollowupClock(unittest.TestCase):
    def test_require_explicit_followup(self):
        line = f"verified 7612-packet-staged-86016 ['{'a'*64}', '365806867', '15.0'] 242.3 378.6 799280640"
        log = f"2026-12-27T00:00:00.900000000Z\n{line}\n2026-12-27T00:06:29.500000000Z\n"
        with self.assertRaises(ValueError):
            capture(log, 7612, 86016)
        self.assertEqual(capture(log, 7612, 86016, 98304)["wall_ns"], 388_600_000_000)
