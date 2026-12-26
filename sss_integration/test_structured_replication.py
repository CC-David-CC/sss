import unittest

from sss.suites.ascii_school.structured_replication import bindings, choose, views
from sss.suites.ascii_school.structured_teaching import panels
from .structured_replication import assess, fit, schedule
from .structured_replicate_masks import recover


class Replication(unittest.TestCase):
    def test_slots_and_disjoint_blocks(self):
        jobs = schedule()
        self.assertEqual(len(set(jobs)), 30)
        self.assertEqual([sum(n == size for n, *_ in jobs) for size in (1, 4, 24)], [6, 12, 12])
        rows = views(panels(24, 48)["validation"])[4]
        self.assertEqual(choose(rows, bindings(rows[5]), blocks=1), list(range(24, 48)))
        with self.assertRaisesRegex(ValueError, "Insufficient"):
            choose(rows[:24], bindings(rows[5]), blocks=1)

    def test_heldout_interface_on_development_only(self):
        rows = views(panels(24, 48)["validation"])
        for cell, size in (("sequence_copy", 1), ("sequence_off", 4), ("packet_on", 24)):
            sample = rows[size]
            practice = [g["original"] for g in sample[:24]]*(32 if size == 1 else 256)
            net, run = fit(cell, 7311, practice, sample[24:32], "cpu", mini=True)
            self.assertEqual(run["rows"][0]["model"], run["initial"])
            end = run["rows"][-1]
            with self.assertRaisesRegex(ValueError, "frozen"):
                assess(net, sample[32:40], run["rows"][0], "cpu")
            out = assess(net, sample[32:40], end, "cpu")
            self.assertEqual(out["controls"]["oracle"]["groups"], 8)
            if size != 1:
                replay = recover(net, sample[32:40], {"heldout": out}, "cpu")
                self.assertEqual(replay["answers"]["free"], out["groups"])
                loc = out["locator"]["stages"][-1]["locations"]
                self.assertEqual(loc["oracle"]["all_rows"], 8)
                self.assertEqual(loc["wrong"]["rows"], 0)
                if size == 4:
                    self.assertEqual(loc["wrong"]["direct"]["exact"], 0)
