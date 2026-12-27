import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_extension import EXTENSIONS, PARENTS, continued
from sss.suites.ascii_school.reader_substeps import SEEDS, batches
from tools.residual.reader_substeps_trajectories import cohort


class StagedExtension(unittest.TestCase):
    def test_match_every_parent_and_order(self):
        self.assertEqual(EXTENSIONS, (61440, 73728))
        self.assertEqual(tuple(PARENTS), SEEDS)
        for seed, runs in cohort("packet", "staged").items():
            a, b = (continued(seed, end) for end in EXTENSIONS)
            self.assertEqual(PARENTS[seed], runs[-1]["sha256"])
            self.assertEqual(digest(a[:49152]), runs[-1]["design"]["order"])
            self.assertEqual(a, b[:61440])
            self.assertEqual(b[24576:], batches(seed, "direct", 49152))
            self.assertEqual(len(b), 73728)

    def test_no_new_seed_or_unregistered_horizon(self):
        for args in ((7611, 61440), (7612, 49152), (7613, 86016)):
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                continued(*args)

    def test_reject_wrong_roots_and_labels(self):
        from tools.residual.reader_substeps_compare import verify

        def trial(start, **kwargs):
            return dict(design=dict(seed=7612, start=start, arch="packet", schedule="staged", **kwargs),
                        archive={}, rows=[])

        parent = dict(sha256="wrong", design=dict(parent="wrong"))
        for start in (49152, 61440):
            with self.assertRaisesRegex(ValueError, "Changed anchor"):
                verify(trial(start), parent, extension=True)
            with self.assertRaisesRegex(ValueError, "Unregistered block"):
                verify(trial(start), parent)
        with self.assertRaisesRegex(ValueError, "Unregistered continuation"):
            verify(trial(36864), parent, extension=True)


class ExtendedReports(unittest.TestCase):
    def test_unregistered_or_incomplete_is_not_a_result(self):
        from unittest.mock import patch
        from tools.residual import reader_substeps_trajectories as trajectories

        for end in (49152, 61441, 86016):
            with self.assertRaisesRegex(ValueError, "Unregistered"):
                trajectories.extended_report(end)
        with patch.object(trajectories, "cohort", return_value={7612: [dict()]}), \
             patch.object(trajectories, "ROOT") as directory:
            directory.__truediv__.return_value.read_bytes.side_effect = FileNotFoundError
            with self.assertRaises(FileNotFoundError):
                trajectories.extended_report(61440)

    def test_original_report_excludes_later_readings(self):
        from tools.residual.reader_substeps_trajectories import report

        histories = {
            seed: [dict(rows=[dict(step=step)], design=dict(seed=seed, arch="packet", schedule="staged"))
                   for step in range(12288, 61441, 12288)] for seed in SEEDS
        }
        with self.assertRaisesRegex(ValueError, "Incomplete history"):
            report(histories)


class CurveChecks(unittest.TestCase):
    def test_two_horizons_and_missing_overlap_at_the_switch(self):
        from unittest.mock import patch
        from xml.etree import ElementTree as ET
        from tools.residual import reader_substeps_extension_chart as plot

        def series(step):
            cells = {}
            for name, count in (("familiar", 1728), ("omitted", 576)):
                cell = dict(membership=dict(n=count), stages=[dict(exact=count, strict=count//2)])
                if step > 24576:
                    cell["change"] = dict(retained=count//4)
                cells[name] = cell
            return dict(rows=[dict(step=step, scores={"fresh": {"native": {"cells": cells}}})])

        for end in EXTENSIONS:
            steps = tuple(range(12288, end+1, 12288))
            runs = {seed: [series(step) for step in steps] for seed in SEEDS}
            with patch.object(plot, "extended_cohort", return_value=(runs, steps)):
                tree = ET.fromstring(plot.chart(end))
                ns = "{http://www.w3.org/2000/svg}"
                lines = tree.findall(f".//{ns}polyline")
                self.assertEqual(len(lines), 21)  # Three legend samples and six panels of three.
                lines = lines[3:]
                for i, line in enumerate(lines):
                    coords = line.get("points").split()
                    self.assertEqual(len(coords), len(steps)-1-int(i % 3 == 2))
                    xs = [float(p.split(",")[0]) for p in coords]
                    self.assertGreaterEqual(min(y-x for x, y in zip(xs, xs[1:])), 70)
                scores = runs[7612][-1]["rows"][0]["scores"]["fresh"]
                scores["native"]["cells"]["omitted"]["change"]["retained"] = 576
                with self.assertRaisesRegex(ValueError, "Impossible retained score"):
                    plot.chart(end)


class MeasuredExtension61440(unittest.TestCase):
    def test_published_cohort_and_curves(self):
        from sss.records import file_sha256
        from tools.residual.reader_substeps_trajectories import ROOT, extended_report
        from tools.residual.reader_substeps_extension_chart import chart

        for seed, sha in zip(SEEDS, (
            "eabecf648ace0a78f5b6f21c9fd8caf119dc762fb8fe350d49ac381ad45b9194",
            "a6d07bf088f1e4d78d51ea86d2125515707a358452bf3282feb0d801f24cdc55",
            "2ed5766b50ed480feb3e4ab8ec438b88d49f6d2f3e26e1afeb143983a311c187",
        ), strict=True):
            path = ROOT/f"compare-{seed}-packet-staged-61440.json"
            self.assertEqual(file_sha256(path), sha)
            for token in (b'"groups"', b'"outputs"', b'/mnt/', b'/home/'):
                self.assertNotIn(token, path.read_bytes())
        body = (ROOT/"EXT-61440.md").read_text()
        for part in extended_report(61440).values():
            self.assertEqual(body.count(part), 1)
        figure = ROOT/"ext-61440.svg"
        self.assertEqual(file_sha256(figure), "874bc4eb9b26c1b0a6abdc85cbb29b655877df0c0ac6b777db0cc917acc408f5")
        self.assertEqual(figure.read_text(), chart(61440))
