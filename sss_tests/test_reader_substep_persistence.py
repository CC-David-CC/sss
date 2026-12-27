import json
import unittest

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_persistence import AT_73728, FOLLOWUP, anchored, plan
from tools.residual.reader_substeps_compare import verify
from tools.residual.reader_substeps_trajectories import ROOT, SEEDS


class Persistence(unittest.TestCase):
    def test_all_parents_and_unbroken_epochs(self):
        self.assertEqual(tuple(AT_73728), SEEDS)
        self.assertEqual(FOLLOWUP, (86016, 98304))
        for seed in SEEDS:
            last = json.loads((ROOT/f"compare-{seed}-packet-staged-73728.json").read_bytes())
            pin = last["sha256"]
            self.assertEqual(pin, last["archive"]["sha256"])
            self.assertTrue(anchored(seed, 86016, pin, last))
            self.assertFalse(anchored(seed, 86016, last["design"]["parent"], last))
            self.assertTrue(anchored(seed, 98304, "next", {"design": {"parent": pin}}))
            self.assertFalse(anchored(seed, 98304, pin, last))
            a, b = (plan(seed, end) for end in FOLLOWUP)
            self.assertEqual(len(a), 86016)
            self.assertEqual(len(b), 98304)
            self.assertEqual(a, b[:86016])
            self.assertEqual(digest(a[:73728]), last["design"]["order"])
            for start in range(73728-192, len(b), 288):
                epoch = b[start:start+288]
                self.assertTrue(all(task == "C" and len(ids) == 8 for task, ids in epoch))
                self.assertEqual(sorted(i for _, ids in epoch for i in ids), list(range(2304)))

    def test_no_unregistered_launch_or_mixed_history(self):
        for seed, end in ((7615, 86016), (7612, 86017), (7612, 110592)):
            self.assertFalse(anchored(seed, end, "wrong", {}))
            with self.assertRaises(ValueError):
                plan(seed, end)
        for end in FOLLOWUP:
            bad = dict(sha256=AT_73728[7613], design=dict(parent=AT_73728[7614]))
            cfg = dict(seed=7612, start=end-12288, arch="packet", schedule="staged")
            trial = dict(design=cfg, archive={}, rows=[])
            with self.assertRaisesRegex(ValueError, "Changed anchor"):
                verify(trial, bad, extension=True)
            with self.assertRaisesRegex(ValueError, "Unregistered block"):
                verify(trial, bad)

    def test_late_ticks_leave_space_without_dropping_data(self):
        from unittest.mock import patch
        from xml.etree import ElementTree as ET
        from tools.residual import reader_substeps_extension_chart as plot

        for end in FOLLOWUP:
            steps = tuple(range(12288, end+1, 12288))
            cells = {name: dict(membership=dict(n=n), stages=[dict(exact=n, strict=0)],
                                change=dict(retained=0)) for name, n in (("familiar", 1728), ("omitted", 576))}
            scores = dict(fresh=dict(native=dict(cells=cells)))
            runs = {seed: [dict(rows=[dict(step=s, scores=scores)]) for s in steps] for seed in SEEDS}
            with patch.object(plot, "extended_cohort", return_value=(runs, steps)):
                chart = ET.fromstring(plot.chart(end))
            ticks = [t for t in chart.findall(".//{*}text") if t.get("y") == "379"]
            xs = [int(t.get("x")) for t in ticks]
            self.assertEqual([t.text for t in ticks].count(f"{end:,}"), 3)
            self.assertGreaterEqual(min(y-x for x, y in zip(xs, xs[1:])), 56)
            lines = chart.findall(".//{*}polyline")[3:]
            self.assertEqual(len(lines), 18)
            for i, line in enumerate(lines):
                self.assertEqual(len(line.get("points").split()), len(steps)-1-int(i % 3 == 2))
