"""Check ordering, concurrent resource accounting and the verified transfer boundary."""

from copy import deepcopy
import unittest

from tools.residual.reader_substeps_switch_clock import SEEDS, STRIDE, history, offsets, summary, waves


def fixture(count=4):
    groups, clocks = [], []
    for i, (fork, start) in enumerate(waves()[:count]):
        group = []
        for j, seed in enumerate(SEEDS):
            d = dict(seed=seed, fork=fork, start=start)
            cells = {family: dict(change=dict(retained=j, gained=3, lost=i))
                     for family in ("familiar", "omitted")}
            row = dict(step=start+STRIDE, scores=dict(fresh=dict(native=dict(cells=cells))))
            group.append(dict(design=d, sha256=f"{i}-{seed}", elapsed=80.1, rows=[row],
                              archive=dict(seconds=10)))
        groups.append(group)
        times = [[5+110*i+j*4+t for t in (0, 81, 86, 96)] for j in range(3)]
        clocks.append(dict(fork=fork, start=start, pins=[b["sha256"] for b in group], times=times))
    return groups, clocks


class SwitchClock(unittest.TestCase):
    def test_shared_prefix_and_alternating_exposure(self):
        self.assertEqual(offsets(), {24576: 9159, 49152: 22386})
        result = summary(*fixture())
        self.assertIn("|24576|27648|5|96|96|96|104|104|9263|22495|", result["cost"])
        self.assertIn("|49152|55296|6|96|96|96|104|208|22594|22715|", result["cost"])
        self.assertIn("|24576|30720|6|96|96|96|104|208|9367|22825|", result["cost"])
        self.assertIn("|24576|30720|familiar|0|1|2|9|9|0.028846|0.000320|", result["rates"])
        all_waves = summary(*fixture(24))["cost"].splitlines()
        self.assertEqual(len(all_waves), 26)
        self.assertIn("|24576|73728|6|96|96|96|104|1664|10823|25025|", all_waves[-1])

    def test_reject_incomplete_mixed_or_short_clocks(self):
        groups, data = fixture()
        for bad in ("overlap", "check", "archive", "short", "seed", "fork", "order", "extra", "count"):
            clocks = deepcopy(data)
            row = clocks[-1]["times"][0]
            if bad == "overlap":
                row[0] -= 7
            elif bad == "check":
                row[2] = row[1]-1
            elif bad == "archive":
                row[-1] -= 3
            elif bad == "short":
                row[1] -= 2
            elif bad == "seed":
                clocks[0]["pins"].reverse()
            elif bad == "fork":
                clocks[-1]["fork"] = 49152
            elif bad == "order":
                clocks.reverse()
            elif bad == "extra":
                clocks[-1]["path"] = "private"
            else:
                clocks.pop()
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                summary(groups, clocks)
        for count in (0, 25, True):
            with self.assertRaises(ValueError):
                history(count)

    def test_second_wave_each_fork(self):
        import json

        from sss.records import file_sha256
        from tools.residual.reader_substeps_field_switch import ROOT, exposure, report

        for filename, pin in (
            ("switch-49152-55296.jsonl", "73a81a61a8c42c14385a98ed989f835426e1750e0011320d285b0785fc6d10cd"),
            ("switch-24576-30720.jsonl", "c350152e6223fd4d2e6049796b05c9d234968b6482805db2f79734c2e158c3e0"),
            ("switch-clock-4.jsonl", "4f72072d31609583e561593c57dfddc98e8839443f52bca062725ebe0ba2acce"),
        ):
            self.assertEqual(file_sha256(ROOT/filename), pin)
        body = (ROOT/"SWITCH-6144.md").read_text()
        waves_seen = history(4)
        clock = [json.loads(line) for line in (ROOT/"switch-clock-4.jsonl").read_bytes().splitlines()]
        paired = {fork: {s: [run for batch in waves_seen for run in batch
                             if (run["design"]["fork"], run["design"]["seed"]) == (fork, s)]
                         for s in SEEDS} for fork in (24576, 49152)}
        for tables in (summary(waves_seen, clock), report(paired[24576]), report(paired[49152])):
            for section in tables.values():
                self.assertIn(section, body)
        self.assertIn(exposure(paired[24576], paired[49152]), body)
        self.assertEqual([r["rows"][0]["scores"]["fresh"]["native"]["cells"]["familiar"]["change"]["retained"]
                          for r in waves_seen[2]], [0, 16, 0])
