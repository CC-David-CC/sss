import unittest

from tools.residual.reader_substeps_summary import STEPS, milestones


class Timing(unittest.TestCase):
    @staticmethod
    def observations(fit, transfer, loss=None):
        rows = []
        for step in STEPS:
            practice = dict(stages=[dict(exact=1536 if step >= fit else 120)])
            strict = 1152 if step >= transfer and step != loss else 0
            retained = min(last, strict) if rows else 0
            block = dict(membership=dict(strict=strict), change=dict(retained=retained))
            rows.append(dict(step=step, scores={k: dict(fields={"26": v}) for k, v in
                        (("practice", practice), ("validation", block), ("fresh", block))}))
            last = strict
        return rows

    def test_sustained_delay_requires_earlier_fit(self):
        self.assertEqual(milestones(self.observations(576, 4608)),
                         dict(fit=1152, retained=6144, sustained=True, delayed=True))
        for fit, transfer, loss in ((576, 576, None), (576, 4608, 9216), (576, 1728, None),
                                    (12288, 576, None), (576, 12288, None)):
            with self.subTest(fit=fit, transfer=transfer, loss=loss):
                self.assertFalse(milestones(self.observations(fit, transfer, loss))["delayed"])
        with self.assertRaises(ValueError):
            milestones(self.observations(576, 4608)[1:])


class StagedReadings(unittest.TestCase):
    def test_sealed_packet_trajectories(self):
        from pathlib import Path
        from sss.records import file_sha256
        from tools.residual.reader_substeps_summary import load, read, report

        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
        paths = [root/f"public-{s}-packet-staged.json" for s in (7612, 7613, 7614)]
        self.assertEqual([file_sha256(p) for p in paths], [
            "cb371b2edb975b82f64ff1ea051c90a9ae5ce20e949384a802e8c42d94ca5330",
            "463d203e9bbe7eabcd2a2b3e8969fdd184a3198744adb20a02a3cafa89864c23",
            "98974f98b3110b3b4ba0bc74dd48ad06935d553ce06db92e9959f73a65398f9f",
        ])
        runs = load(paths)
        lines = (root/"README.md").read_text().splitlines()
        for line in report(runs).splitlines():
            if line:
                self.assertIn(line, lines)
        for run, path, kept, complete, speed in zip(runs, paths, (1108, 1152, 1152), (533, 576, 576),
                                           (2.972, 3.087, 3.016), strict=True):
            rows = run["rows"]
            self.assertFalse(milestones(rows)["delayed"])
            self.assertTrue(milestones(rows)["sustained"])
            self.assertEqual(read(rows[-1], "fresh")["change"]["retained"], kept)
            self.assertEqual(round(kept/run["elapsed"], 3), speed)
            fresh = rows[-1]["scores"]["fresh"]
            field = fresh["selection"]["conflict"]
            self.assertEqual((field["n"], field["both"], field["changed"]), (1072, 0, 0))
            self.assertEqual([fresh["fields"][k]["stages"][-1]["exact"] for k in ("29", "30")], [0, 0])
            for name in ("blind", "constant", "identity", "shifted"):
                self.assertEqual(fresh["fields"]["26"]["controls"][name]["strict"], 0)
            native = fresh["native"]["cells"]["omitted"]
            self.assertEqual(native["dependency"]["native"]["second_miss"], dict(n=576, exact=53))
            self.assertEqual(native["membership"]["strict"], 0)
            external = fresh["reuse"]["26"]["free"]["omitted"]
            self.assertEqual((external["valid"], external["membership"]["strict"]), (576, complete))
            self.assertEqual(fresh["reuse"]["30"]["free"]["omitted"]["both"], 0)
            self.assertNotIn('"groups"', path.read_text())
