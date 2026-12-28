"""Synthetic serial clocks, including one abandoned block before an accepted retry."""

from copy import deepcopy
from unittest import TestCase

from tools.residual.reader_substeps_longer_cost import audit, capture, collect, roster
from .test_reader_substep_lag_cost import fixture


def inputs(end):
    logs, blocks = [], {}
    for i, (seed, step) in enumerate(roster(end)):
        text, block = fixture(seed, step)
        text = text.replace("lag-", "longer-")
        if i == 3:
            text = text.replace(f"-{step} ", f"-{step}-retry1 ")
        start = 2*i + 6*(i >= 3)
        logs.append(text.replace("21:00:", f"21:{start:02d}:").replace("21:01:", f"21:{start+1:02d}:"))
        blocks.setdefault(seed, []).append(block)
    return logs, blocks


class LongerCost(TestCase):
    def test_serial_elapsed_includes_interruption_once(self):
        for end, n in ((196608, 12), (245760, 24)):
            logs, blocks = inputs(end)
            rows = collect(logs, end)
            self.assertEqual(len(rows), n)
            self.assertEqual(rows[3]["retry"], 1)
            self.assertEqual(rows[3]["gap_ns"], 380*10**9)
            self.assertEqual(rows[0]["gap_ns"], 0)
            # 100 seconds of active work each, 20 seconds between, one 360-second interruption.
            span = n*120-20+360
            result = audit(rows, blocks, end)
            self.assertIn(f"{span:,.3f} elapsed seconds", result)
            self.assertIn(f"{n*98304:,} verified", result)
            self.assertEqual(result.count(f"{n*100/span:.6f}"), 2)
            self.assertEqual(collect(logs[:12], 196608), rows[:12])

    def test_exclude_bad_inputs(self):
        logs, blocks = inputs(196608)
        records = collect(logs, 196608)
        for row in (dict(gap_ns=-1), dict(gap_ns=True), dict(retry=-1), dict(retry=10),
                    dict(retry=1, gap_ns=0)):
            bad = deepcopy(records)
            bad[3].update(row)
            with self.assertRaises(ValueError):
                audit(bad, blocks, 196608)
        for bad in (records[:-1], records[::-1], records[1:]+records[1:2]):
            with self.assertRaises(ValueError):
                audit(bad, blocks, 196608)
        for bad in (logs[:-1], logs+logs[:1], [logs[0]]+logs, logs[::-1]):
            with self.assertRaises(ValueError):
                collect(bad, 196608)
        with self.assertRaises(ValueError):
            roster(159744)

    def test_clock_cannot_replace_receipt(self):
        logs, blocks = inputs(196608)
        rows = collect(logs, 196608)
        for change in (dict(sha256="a"*64), dict(size=0), dict(relay=0), dict(observed=[81., 49., 8])):
            bad = deepcopy(rows)
            bad[1]["clock"].update(change)
            with self.assertRaises(ValueError):
                audit(bad, blocks, 196608)

    def test_overlapping_or_wrong_attempt(self):
        logs, _ = inputs(196608)
        args = 7612, 172032
        for bad in (logs[3].replace("retry1", "retry0"), logs[3].replace("longer", "lag"),
                    logs[3]+"\n"+logs[3]):
            with self.assertRaises(ValueError):
                capture(bad, *args, None)
        _, stop = capture(logs[3], *args, None)
        with self.assertRaises(ValueError):
            capture(logs[3], *args, stop)
