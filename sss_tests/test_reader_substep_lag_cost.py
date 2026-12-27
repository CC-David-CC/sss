"""Use artificial clocks and strict counts without claiming follow-up results."""

from unittest import TestCase
from unittest.mock import patch

from tools.residual.reader_substeps_lag_cost import capture, durations, jobs, report


def fixture(seed, step):
    pin = f"{step+seed:064x}"
    lines = ["2026-12-27T21:00:00.000000001Z",
             f"Verified lag-{seed}-{step} {pin} 365806931 30.5 81.0 50.0 800000000",
             "2026-12-27T21:01:40.000000001Z"]
    change = dict(retained=100, gained=2, lost=4)
    cells = {key: dict(change=change) for key in ("familiar", "omitted")}
    run = dict(design=dict(seed=seed, schedule="staged", arch="packet", tokens=9830400),
               archive=dict(sha256=pin, size=365806931, seconds=30.5), sha256=pin, elapsed=81.,
               setup_s=1., restore_s=1., boundary_s=2., split_s=2., save_s=14., peak=800000000,
               rows=[dict(step=step, train_s=50., probe_s=10.,
                          scores=dict(fresh=dict(native=dict(cells=cells))))])
    return "\n".join(lines), run


class LagCost(TestCase):
    def test_overlap(self):
        log, run = fixture(7612, 110592)
        entry = capture(log, 7612, 110592)
        self.assertEqual(durations(entry, run)[-3:], (30.5, 81., 100.))
        with self.assertRaises(ValueError):
            durations(dict(entry, sha256="f"*64), run)
        with self.assertRaises(ValueError):
            durations(entry, dict(run, split_s=12.))
        with self.assertRaises(ValueError):
            durations(entry, dict(run, peak=1))

    def test_bad_clocks(self):
        log, _ = fixture(7612, 110592)
        for bad in (log+"\n"+log, log.replace("21:01", "22:01"), log.replace("7612", "7613"),
                    log.replace("21:01", "20:01"), "\n".join(log.splitlines()[1:])):
            with self.assertRaises(ValueError):
                capture(bad, 7612, 110592)

    def test_all_cells(self):
        for end, size in ((122880, 6), (147456, 12)):
            runs, clocks = {}, []
            for seed, step in jobs(end):
                log, run = fixture(seed, step)
                runs.setdefault(seed, []).append(run)
                clocks.append(capture(log, seed, step))
            self.assertEqual(size, len(clocks))
            with patch("tools.residual.reader_substeps_lag_cost.histories", return_value=runs):
                text = report(clocks, end)
                self.assertEqual(text.count("0.02000"), 2*size)
                self.assertEqual(text.count("0.08000"), 2*size)
                with self.assertRaises(ValueError):
                    report(clocks[::-1], end)
                with self.assertRaises(ValueError):
                    report(clocks[:-1], end)
