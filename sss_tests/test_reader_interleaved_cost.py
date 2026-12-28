"""Serial clock accounting fixtures. No model outcomes or private logs."""

from copy import deepcopy
import unittest

from tools.residual.reader_interleaved_cost import collect, jobs, measure, stem


def fixture(end):
    logs, grid = [], {}
    for i, key in enumerate(jobs(end), 1):
        step, seed, arch = key
        pin = f"{i:064x}"
        name = stem(*key) + ("-retry1" if i == 3 else "")
        logs.append(f"2026-12-28T11:{i:02d}:00.000000001Z\n"
                    f"Verified {name} {pin} 365800000 2.5 21.0 12.0 4096\n"
                    f"2026-12-28T11:{i:02d}:30.000000001Z\n")
        cfg = dict(arch=arch, seed=seed, schedule="interleaved", tokens=9830400)
        rows = [dict(step=step, train_s=12., probe_s=3.)]
        grid[key] = dict(design=cfg, sha256=pin, rows=rows, elapsed=21., peak=4096,
                         archive=dict(sha256=pin, size=365800000, seconds=2.5),
                         setup_s=1., restore_s=1., boundary_s=1., split_s=1., save_s=1.)
    return logs, grid


class InterleavedCost(unittest.TestCase):
    def test_joint_time_charges_every_gap_once(self):
        for end, n in ((61440, 6), (73728, 12)):
            logs, grid = fixture(end)
            clocks = collect(logs, end)
            result = measure(clocks, grid, end)
            self.assertEqual(len(result), n)
            self.assertEqual(result[2]["retry"], 1)
            self.assertEqual(result[0]["examples_per_wall_s"], 98304/30)
            self.assertEqual(result[-1]["cumulative_s"], 60*n-30)
            self.assertEqual(result[-1]["cumulative_examples_per_s"], 98304*n/(60*n-30))
            self.assertNotIn("2026-", str(clocks))

    def test_first_retry_needs_its_original_clock(self):
        logs, grid = fixture(61440)
        logs[0] = logs[0].replace("61440 ", "61440-retry1 ")
        with self.assertRaises(ValueError):
            measure(collect(logs, 61440), grid, 61440)
        clocks = collect(logs, 61440, "2026-12-28T11:00:30.000000001Z")
        self.assertEqual(measure(clocks, grid, 61440)[-1]["cumulative_s"], 360)

    def test_unmatched_and_overlapping_intervals(self):
        logs, _ = fixture(73728)
        for bad in (logs[:-1], logs[::-1], [*logs, logs[-1]],
                    [logs[0].replace(":30.", ":00."), *logs[1:]],
                    [logs[0]+logs[0], *logs[1:]],
                    [logs[0].replace("11:01:30", "11:02:01"), *logs[1:]]):
            with self.assertRaises(ValueError):
                collect(bad, 73728)

    def test_charge_only_bound_receipts(self):
        logs, grid = fixture(61440)
        clocks = collect(logs, 61440)
        for field, value in (("arch", "sequence"), ("seed", 7613), ("step", 73728),
                             ("run", 22.), ("peak", 4095), ("train", 11.), ("relay", 2.4),
                             ("size", 365800001), ("sha256", clocks[1]["sha256"]),
                             ("wall_ns", 10**9), ("gap_ns", -1), ("private", "extra")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                measure([dict(clocks[0], **{field: value}), *clocks[1:]], grid, 61440)
        bad = deepcopy(grid)
        bad[jobs(61440)[0]]["restore_s"] = 7.
        with self.assertRaises(ValueError):
            measure(clocks, bad, 61440)
