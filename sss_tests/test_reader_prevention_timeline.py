"""Fictional histories. No model, weight or training data required."""

from itertools import combinations, product
import unittest

from sss_tests.test_reader_signal_verify import example as signal_stub
from tools.residual.reader_prevention_timeline import (
    ARMS, LAGS, METRICS, N, SEEDS, SIZES, SPLITS, START, TIMES, TIMING,
    calendar, decisions, deltas, equal_lag, practice, tables, trajectory,
)


def probe(a, b):
    return dict(kept=len(a & b), gained=len(b-a), lost=len(a-b))


def make_pairs(index):
    def pair(a, b, p, s, t, m):
        return dict(before=a, after=b, panel=p, metric=m, **probe(index[a, p, s], index[b, p, t]))
    return dict(
        pairs=[dict(pair(a, b, p, t, t, m), offset=t)
               for (a, b), p, t, m in product(combinations(ARMS, 2), SPLITS, TIMES, METRICS)],
        lag_pairs=[dict(pair(a, b, p, s, t, m), before_offset=s, after_offset=t)
                   for (a, b), p, (s, t), m in product(TIMING, SPLITS, LAGS, METRICS)],
    )


def fake():
    row = signal_stub()[0]["arms"]["answer"]["rows"][1]
    readings = [dict(row, offset=t, step=START+t) for t in TIMES]
    arms = {}
    for a in ARMS:
        start = 0 if a in ("early", "swap_early") else 16
        updates = [dict(applied=(a != "sham" and start < t <= start+16),
                        field=.5 if t <= 32 else None) for t in range(1, 129)]
        arms[a] = dict(rows=readings, updates=updates)
    pairs = make_pairs({k: set(range(N)) for k in product(ARMS, SPLITS, TIMES)})
    histories = [dict(arm=a, panel=p, metric=m, counts=[0]*255+[N])
                 for a, p, m in product(ARMS, SPLITS, METRICS)]
    return {s: dict(seed=s, arms=arms, histories=histories, **pairs) for s in SEEDS}


class TestPreventionTimeline(unittest.TestCase):
    def test_all_binary_paths_independent_oracle(self):
        for bits in product((False, True), repeat=len(TIMES)):
            counts = [0]*256
            counts[sum(2**j for j, yes in enumerate(bits) if yes)] = N
            for j, r in enumerate(trajectory(counts)):
                prefix = bits[:j+1]
                self.assertEqual(r["protected"], N*all(prefix))
                self.assertEqual(r["returned"], N*(bits[0] and not all(prefix) and bits[j]))
                self.assertEqual(r["acquired"], N*(not bits[0] and bits[j]))
                self.assertEqual(r["missing"], N*(any(prefix) and not bits[j]))
                self.assertEqual(r["never"], N*(not any(prefix)))
                if j:
                    self.assertEqual(r["first_loss"], N*(all(bits[:j]) and not bits[j]))
                    self.assertEqual(r["first_pass"], N*(not any(bits[:j]) and bits[j]))
                    self.assertEqual(r["kept"], N*all(bits[j-1:j+1]))
                    self.assertEqual(r["lost"], N*(bits[j-1] and not bits[j]))
                    self.assertEqual(r["gained"], N*(bits[j] and not bits[j-1]))
                else:
                    self.assertIsNone(r["gained"])

    def test_same_marginals_and_changes_different_retention(self):
        # Last five probes repeat the third. Each arm passes 48 at each point.
        def count(ids):
            return list(trajectory([24 if k in ids else 0 for k in range(256)]))
        x = count([0, 3, 253, 254])
        y = count([1, 2, 252, 255])
        self.assertEqual([(v["correct"], v["lost"]) for v in x],
                         [(v["correct"], v["lost"]) for v in y])
        self.assertEqual((x[-1]["protected"], y[-1]["protected"]), (0, 24))
        self.assertEqual((x[-1]["returned"], y[-1]["returned"]), (24, 0))

    def test_histogram_invariants(self):
        for data in ([96], [0]*256, [0]*254+[-1, 97], [0]*254+[True, 95], [0]*255+[96.]):
            with self.assertRaises(ValueError):
                list(trajectory(data))

    def test_clocks(self):
        self.assertEqual(calendar("early", 32), dict(dose=16, since_last=16))
        self.assertEqual(calendar("late", 32), dict(dose=16, since_last=0))
        self.assertEqual(calendar("swap_late", 16), calendar("sham", 128))
        self.assertEqual(calendar("early", 16), calendar("swap_late", 32))
        self.assertEqual(calendar("swap_early", 128)["since_last"], 112)
        self.assertEqual(calendar("late", 128)["since_last"], 96)

    def test_misplaced_reminder(self):
        events = fake()[7612]["arms"]["late"]["updates"]
        for i, k, val in [(0, "applied", True), (16, "applied", False), (31, "field", None),
                          (32, "field", 0.), (16, "applied", 1)]:
            bad = events.copy()
            bad[i] = dict(events[i], **{k: val})
            with self.assertRaises(ValueError):
                list(practice(7612, "late", bad))

    def test_matched_orientation(self):
        cells = {}
        for i, a in enumerate(ARMS):
            for t, p in product(TIMES, SPLITS):
                shift = 0 if not calendar(a, t)["dose"] else i+t//16
                cells[a, p, t] = set(range(shift, 28+2*shift))
        data = dict(seed=7612, **make_pairs(cells))
        grid = {k: dict.fromkeys(METRICS, len(v)) for k, v in cells.items()}
        lines = list(deltas(data, grid))
        lags = list(equal_lag(data, grid))
        for row in lines+lags:
            a, b = row["contrast"].split("_minus_")
            m, n = row.get("early_offset", row.get("offset")), row.get("late_offset", row.get("offset"))
            x, y = cells[a, row["panel"], m], cells[b, row["panel"], n]
            self.assertEqual(probe(y, x), {k: row[k] for k in ("kept", "lost", "gained")})
            self.assertEqual(row["net"], len(x)-len(y))
        self.assertTrue(any(r["lost"] and r["gained"] and r["net"] < 0 for r in lags))

    def test_equal_marginals_wrong_inactive_overlap(self):
        value = set(range(90))
        cells = {k: value for k in product(ARMS, SPLITS, TIMES)}
        cells["late", "fresh", 16] = set(range(1, 91))
        grid = {k: dict.fromkeys(METRICS, 90) for k in cells}
        with self.assertRaises(ValueError):
            list(deltas(dict(seed=7612, **make_pairs(cells)), grid))

    def test_projections(self):
        out = tables(fake())
        self.assertEqual({k: len(v) for k, v in out.items()}, SIZES)
        self.assertTrue(all(r["protected"] == N for r in out["history"]))
        self.assertTrue(all(r["common"] == 0 and r["ties"] == 6 for r in out["signs"]))

    def test_broken_projections(self):
        for field in ("pairs", "lag_pairs", "histories"):
            reports = fake()
            items = reports[7612][field]
            items[-1] = items[0]
            with self.assertRaises(ValueError):
                tables(reports)
        data = fake()
        data[7612]["histories"][0]["counts"] = [96]+[0]*255
        with self.assertRaises(ValueError):
            tables(data)

    def test_ties_reversals_and_control_failures(self):
        signs = tables(fake())["signs"]
        for row in signs:
            if row["metric"] != "path":
                continue
            t, pair = row["offset"], row["contrast"]
            if pair == "early_minus_late":
                row["common"] = -1 if t == 64 else 1
            if pair in ("early_minus_swap_early", "early_minus_sham", "late_minus_sham"):
                row["common"] = 1
            if pair == "late_minus_swap_late" and t != 128:
                row["common"] = 1
        found = {r["offset"]: r for r in decisions(signs) if r["metric"] == "path"}
        self.assertEqual(found[32]["early_advantage"], 1)
        self.assertEqual(found[64]["late_advantage"], 1)
        self.assertEqual(found["all"]["early_advantage"], 0)
        self.assertEqual(found["all"]["late_advantage"], 0)
        self.assertEqual(found["all"]["early_specific"], 1)
        self.assertEqual(found[32]["late_specific"], 1)
        self.assertEqual(found[128]["late_specific"], 0)
        self.assertEqual(found["all"]["late_specific"], 0)
