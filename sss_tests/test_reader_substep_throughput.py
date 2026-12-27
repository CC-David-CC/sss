import unittest

from tools.residual.reader_substeps_throughput import END, WAVES, capture, rates


class Throughput(unittest.TestCase):
    def setUp(self):
        self.logs, self.runs = [], {}
        for wave, seconds in zip(WAVES, (10, 15), strict=True):
            lines = ["2026-12-27T09:59:59.123456789Z"]
            for seed in reversed(wave):
                pin = f"{seed:064x}"
                lines.append(f"verified {seed}-packet-direct-12288 ['{pin}', '365900000', '2']")
                row = dict(step=END, train_s=5, interval={"C": dict(count=END)}, probe_s=1)
                cfg = dict(seed=seed, schedule="direct", arch="packet", start=0)
                self.runs[seed] = [dict(archive=dict(sha256=pin, seconds=2), design=cfg,
                                        sha256=pin, rows=[row], elapsed=9, save_s=2)]
            lines.append(f"2026-12-27T10:00:{seconds-1:02}.123456789Z")
            self.logs.append("\n".join(lines))
        self.runs = dict(sorted(self.runs.items()))
        self.waves = [capture(log, ids) for log, ids in zip(self.logs, WAVES, strict=True)]

    def test_count_complete_waves_once(self):
        self.assertEqual(self.waves[0]["wall_ns"], 10_000_000_000)
        self.assertEqual(self.waves[1]["wall_ns"], 15_000_000_000)
        t = rates(self.waves, self.runs)
        self.assertEqual(t["ratio"], "1.333")
        self.assertIn("|196608|15.000|13107.20|", t["wall"])
        self.assertNotIn("2026", str(self.waves))

    def test_missing_or_repeated_success_rejected(self):
        for log in (self.logs[0], self.logs[1].replace("7614", "7613")):
            with self.assertRaisesRegex(ValueError, "Incomplete wave"):
                capture(log, WAVES[1])
        with self.assertRaisesRegex(ValueError, "both wall"):
            capture(self.logs[0].splitlines()[1], WAVES[0])
        with self.assertRaisesRegex(ValueError, "Clock reversed"):
            capture("\n".join(reversed(self.logs[0].splitlines())), WAVES[0])

    def test_archive_seed_and_time_are_bound(self):
        wave = self.waves[1]
        for patch in (dict(endpoints=wave["endpoints"][::-1]), dict(seeds=[7613, 7613]),
                      dict(wall_ns=8_000_000_000), dict(wall_ns=True), dict(extra=True)):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                rates([self.waves[0], dict(wave, **patch)], self.runs)
        self.runs[7613][0]["rows"][0]["interval"]["C"]["count"] -= 1
        with self.assertRaisesRegex(ValueError, "Exposure"):
            rates(self.waves, self.runs)


class DirectPacketReport(unittest.TestCase):
    def test_public_tables_and_pins(self):
        import json
        from sss.records import file_sha256
        from tools.residual.reader_substeps_throughput import RECEIPT, report

        pins = {
            "compare-7612-packet-direct-12288.json": "1d7eee70d0476529bcd306e930792368382b6f9c8b09acb4a1b9c0d04dfb8c20",
            "compare-7613-packet-direct-12288.json": "ebf85c49546ca98c94a8b031b93ade938029231c824430d4b9cdf4d6e937ff19",
            "compare-7614-packet-direct-12288.json": "ec13e9c84a23161ed48143f1a15fadbf3f0d01fb236a7a7e82d7750925b0c794",
            "direct-timing.json": "51ee8e4da38273f98595bd804acb27944fd72440cb83da91c5a520b47b4e2fd2",
        }
        for name, pin in pins.items():
            self.assertEqual(file_sha256(RECEIPT.parent/name), pin)
        written = (RECEIPT.parent/"DIRECT-TIMING.md").read_text()
        for value in report(json.loads(RECEIPT.read_bytes())).values():
            self.assertIn(value, written)

    def test_distinct_responses_and_shortcuts(self):
        from tools.residual.reader_substeps_trajectories import cohort
        runs = cohort("packet", "direct", END)
        for seed, distinct in ((7612, 1), (7613, 11), (7614, 4)):
            scores = runs[seed][0]["rows"][-1]["scores"]["fresh"]["native"]["cells"]
            for name, n, reversed_count in (("familiar", 1728, 33), ("omitted", 576, 11)):
                cell = scores[name]
                final = cell["stages"][-1]
                self.assertEqual(final["strict"], 0)
                self.assertEqual(final["common"]["distinct"], distinct)
                if seed == 7612:
                    self.assertEqual(final["common"]["most_common"], n*6)
                    self.assertEqual(final["edits"]["key"]["flips"], 0)
                controls = cell["controls"]
                self.assertEqual([controls[k]["strict"] for k in
                                  ("solver", "constant", "blind", "shifted", "reversed")],
                                 [n, 0, 0, 0, reversed_count])
