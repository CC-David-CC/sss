"""Falsification cases for the generic paired score, without a model or outside data."""
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from tools.residual import cross_domain_controls as c


class EvidenceControls(unittest.TestCase):
    def test_signal_keeps_every_power_bin(self):
        groups = list(c.phase_groups())
        self.assertEqual(len(groups), 16)
        self.assertEqual(len({s for group in groups for s in group}), 64)
        for group in groups:
            # Exact four-point transform. Compare absolute squares, including the DC and Nyquist bins.
            powers = set()
            for a, b, d, e in group:
                f = (a-d)**2+(b-e)**2
                powers.add(((a+b+d+e)**2, f, (a-b+d-e)**2, f))
            self.assertEqual(len(powers), 1)
            self.assertEqual(group[1], (group[0][0], *group[0][:0:-1]))
            self.assertEqual(group[2], tuple(-x for x in group[0]))
            self.assertEqual([c.phase(s) for s in group], ["0\n", "1\n", "0\n", "1\n"])

    def test_balanced_histograms_can_hide_lost_phase(self):
        good = c.measure(c.phase_groups(), c.phase)
        bad = c.measure(c.phase_groups(), c.power_only)
        for result in (good, bad):
            self.assertEqual((result["distinct"], result["most_common"]), (2, 32))
            self.assertEqual(result["nuisance"]["flips"], 0)
        self.assertEqual((good["complete"], bad["complete"], bad["constant"]), (16, 0, 16))
        self.assertEqual((bad["exact"], bad["relevant"]["both"], bad["nuisance"]["both"]), (32, 0, 16))

    def test_service_counts_match_on_all_views(self):
        seen = set()
        for family in c.queue_groups():
            for i, item in enumerate(family):
                n = len(item.services)//2
                self.assertEqual(Counter(k for k, _ in item.services), {0: n, 1: n})
                self.assertEqual(Counter(v for _, v in item.services), {0: n, 1: n})
                self.assertEqual(c.deliver(item), str(i % 2)+"\n")
                self.assertEqual(c.deliver(item, swap=True), str(1-i % 2)+"\n")
                if i >= 2:
                    before = family[i-2]
                    for name in (0, 1):
                        self.assertEqual([v for k, v in item.services if k == name],
                                         [v for k, v in before.services if k == name])
                seen.add((n, item.request))
        self.assertEqual(seen, {(n, i) for n in range(1, 5) for i in (0, 1)})

    def test_flipping_every_time_can_be_entirely_wrong(self):
        good = c.measure(c.queue_groups(), c.deliver)
        wrong = c.measure(c.queue_groups(), lambda x: c.deliver(x, swap=True))
        self.assertEqual(good["relevant"], {"pairs": 16, "both": 16, "flips": 16})
        self.assertEqual(wrong["relevant"], {"pairs": 16, "both": 0, "flips": 16})
        self.assertEqual(wrong["nuisance"], {"pairs": 16, "both": 0, "flips": 0})
        self.assertEqual((wrong["exact"], wrong["constant"], wrong["most_common"]), (0, 0, 16))

    def test_wrong_service_order_can_break_invariance(self):
        last = c.measure(c.queue_groups(), lambda x: c.reply(x.services[-1][1]))
        self.assertEqual(last["relevant"], {"pairs": 16, "both": 8, "flips": 16})
        self.assertEqual(last["nuisance"], {"pairs": 16, "both": 0, "flips": 16})
        self.assertEqual((last["complete"], last["exact"]), (0, 16))

    def test_first_lost_distinction_is_exactly_the_expiry_tick(self):
        for h in (1, 2, 4, 8):
            a, b = c.State(0, 0, h), c.State(1, 0, h)
            for _ in range(h):
                self.assertNotEqual(a, b)
                a, b = c.advance(a), c.advance(b)
            self.assertEqual(a, b)
            self.assertEqual(c.advance(a), a)
            for t in range(h+2):
                recall = c.memory_groups(h, t, "recall")
                latest = c.memory_groups(h, t, "latest")
                self.assertCountEqual(recall[0], latest[0])
                self.assertEqual(len(set(recall[0])), 4 if t < h else 2)
                old = c.measure(recall, lambda s: c.reply(s.current))
                now = c.measure(latest, lambda s: c.reply(s.current))
                self.assertEqual(old["complete"], int(t < h))
                self.assertEqual(now["complete"], 1)
                if t >= h:
                    self.assertEqual(old["exact"], 2)
                    self.assertEqual(old["nuisance"]["flips"], 2)
                    self.assertEqual(old["relevant"]["both"], 0)

    def test_incomplete_or_missing_views_are_never_correct(self):
        group = next(c.queue_groups())
        for groups in ([], [group[:3]], [group + group]):
            with self.assertRaises(ValueError):
                c.measure(groups, c.deliver)
        with self.assertRaises(ValueError):
            c.measure([group], lambda _: None)
        no_stop = c.measure([group], lambda x: c.deliver(x).strip())
        self.assertEqual(no_stop["exact"], 0)
        self.assertEqual(no_stop["relevant"]["flips"], 2)

    def test_invalid_contract(self):
        for args in [(True, 0, "recall"), (1, False, "latest"), (1, -1, "recall"),
                     (1, 3, "latest"), (3, 1, "recall"), (4, 4, "other")]:
            with self.assertRaises(ValueError):
                c.memory_groups(*args)
        for value in (2, -1, 1.0, True, "1", None):
            with self.assertRaises(ValueError):
                c.reply(value)

    def test_exact_grid_and_bad_transition(self):
        report = c.audit()
        self.assertEqual(len(report), 52)
        self.assertEqual(len({(r["domain"], r["policy"], r["horizon"], r["step"]) for r in report}), 52)
        self.assertEqual(report, c.audit())
        with patch.object(c, "advance", lambda s: s):
            with self.assertRaisesRegex(ValueError, "memory"):
                c.audit()

    def test_every_documented_count_matches_the_executed_control(self):
        doc = Path(__file__).resolve().parents[1] / "docs/residual/CROSS-DOMAIN-CONTROLS.md"
        table = [[field.strip() for field in row.split("|")[2:-1]]
                 for row in doc.read_text(encoding="utf-8").splitlines()
                 if row.startswith("| ") and "/" in row]
        self.assertEqual(len(table), 9)
        seen = set()
        for i, row in enumerate(c.audit()):
            cell = i
            if row["domain"] == "memory":
                cell = 8 if row["policy"] == "latest" else 6 + int(row["step"] >= row["horizon"])
            seen.add(cell)
            fractions = [(row["exact"], row["total"]), (row["complete"], row["families"])]
            for name in ("relevant", "nuisance"):
                fractions.extend((row[name][field], row[name]["pairs"]) for field in ("both", "flips"))
            self.assertEqual(table[cell], [f"{a}/{b}" for a, b in fractions])
        self.assertEqual(seen, set(range(9)))

    def test_reject_wrong_destination_even_with_balanced_service(self):
        swap = c.deliver
        with patch.object(c, "deliver", lambda x: swap(x, swap=True)):
            with self.assertRaisesRegex(ValueError, "queue"):
                c.audit()


if __name__ == "__main__":
    unittest.main()
