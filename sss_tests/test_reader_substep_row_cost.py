"""Timing fixtures for both row-order reports. No training or private inputs."""

from copy import deepcopy
import unittest

from sss.records import digest
from tools.residual.reader_substeps_row_cost import MILESTONES, audit, collect, jobs, rates


def fixtures(end):
    logs, grid = [], {}
    for i, key in enumerate(jobs(end)):
        seed, arm, step = key
        token = digest([seed, arm, step])
        stem = f"rows-{seed}-{arm}-{step}"+("-retry1" if i == 1 else "")
        logs.append(f"2026-01-01T01:{i:02d}:01.000000000Z\n"
                    f"Verified {stem} {token} 365807699 1.0 15.0 5.0 4000\n"
                    f"2026-01-01T01:{i:02d}:21.000000000Z\n")
        cells = {k: dict(change=dict(retained=2, gained=1, lost=4)) for k in ("familiar", "omitted")}
        grid[key] = dict(sha256=token, elapsed=15., peak=4000,
                         archive=dict(sha256=token, size=365807699, seconds=1.),
                         design=dict(seed=seed, arch="packet", schedule="staged", tokens=9830400,
                                     presentation=dict(arm=arm)),
                         rows=[dict(step=step, train_s=5., probe_s=4.,
                                    scores=dict(fresh=dict(native=dict(cells=cells))))],
                         setup_s=1., restore_s=1., boundary_s=1., split_s=1., save_s=1.)
    return logs, grid


class RowClocks(unittest.TestCase):
    def test_throughput(self):
        for end in MILESTONES:
            logs, grid = fixtures(end)
            measurements = audit(collect(logs, end), grid, end)
            self.assertEqual(measurements[1]["prior_gap"], 40)
            self.assertEqual(measurements[1]["retry"], 1)
            results = rates(measurements, grid)
            self.assertEqual(len(results), 6)
            self.assertEqual(results[0]["elapsed"], len(logs)*10)
            self.assertEqual(results[-1]["elapsed"], 60*len(logs)-40)
            self.assertEqual(results[-1]["requests"], len(logs)*98304)
            self.assertEqual(results[-1]["lost"], len(logs)*4)

    def test_reject_incomplete_misordered_or_overlapping(self):
        end = MILESTONES[0]
        logs, _ = fixtures(end)
        for bad in [logs[1:], logs[::-1], [logs[0]+logs[0], *logs[1:]],
                    [logs[0], logs[1].replace("01:01:", "01:00:"), *logs[2:]]]:
            with self.assertRaises(ValueError):
                collect(bad, end)

    def test_first_retry_needs_original_start(self):
        end = MILESTONES[0]
        logs, grid = fixtures(end)
        logs[0] = logs[0].replace("159744 ", "159744-retry1 ")
        with self.assertRaises(ValueError):
            audit(collect(logs, end), grid, end)
        retry = collect(logs, end, "2026-01-01T00:59:01.000000000Z")
        self.assertEqual(audit(retry, grid, end)[0]["prior_gap"], 60)

    def test_unmatched_receipt(self):
        end = MILESTONES[0]
        logs, grid = fixtures(end)
        records = collect(logs, end)
        for changes in ({"arm": "original"}, {"gap_ns": 0}, {"retry": -1}):
            bad = deepcopy(records)
            bad[1].update(changes)
            with self.assertRaises(ValueError):
                audit(bad, grid, end)
        for field, value in (("sha256", "1"*64), ("size", 1), ("observed", [13., 4., 4000])):
            bad = deepcopy(records)
            bad[0]["clock"][field] = value
            with self.assertRaises(ValueError):
                audit(bad, grid, end)
