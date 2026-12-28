"""Check the timing of future contrasts, interrupted fits and strict retention arithmetic."""

from copy import deepcopy
from unittest import TestCase

from tools.residual.reader_substeps_lag_loss import (
    BASE, FIRST, MILESTONES, SEEDS, STEP, analyze, earlier, indexed, losses, results, signals,
)


def block(start, left, right):
    # The first observation covers a quarter of the block.
    rows = []
    for end, count, value in ((3072, 3072, left), (12288, 9216, right)):
        v = [0.]*14
        v[0], v[1], v[8], v[9] = value, .25, 1., 2.
        rows.append(dict(step=start+end, interval={"C": dict(count=count, mean=v)}))
    return dict(design=dict(start=start), rows=rows)


def cell(n, k):
    base = dict(n=0, exact=0)
    paths = dict(both=dict(n=n, exact=k), first_miss=base, second_miss=base)
    return dict(stages=[{}, dict(native=[n, 0]), dict(native=[0, n]),
                        dict(exact=k, strict=k, stop=n, common=dict(families=n))],
                membership=dict(n=n, strict=k), change=dict(retained=k, lost=0, gained=0),
                dependency=dict(native=paths))


def histories(end):
    runs = {}
    for seed in SEEDS:
        rows = []
        for t in range(FIRST, end+1, STEP):
            item = block(t-STEP, 1.0, 1.0)
            item["design"].update(seed=seed, schedule="staged", arch="packet", mini=False)
            groups = {}
            for panel in ("practice", "validation", "fresh"):
                n = 768 if panel == "practice" else 576
                groups[panel] = dict(native=dict(cells={"familiar": cell(3*n, 3*n), "omitted": cell(n, 0)}))
            item["rows"][-1]["scores"] = groups
            rows.append(item)
        runs[seed] = rows
    return runs


class Forecast(TestCase):
    def test_weight_and_fields(self):
        reading = block(86016, 0., 1.)
        means = losses(reading)
        self.assertEqual(means, {"answer": .75, "objective": 1.1875})
        reading["rows"][0]["interval"]["C"]["count"] -= 1
        with self.assertRaises(ValueError):
            losses(reading)

    def test_edges_and_interruption(self):
        points = dict.fromkeys(range(FIRST, BASE+1, STEP), (2189, 1556))
        x = earlier(points, BASE)
        self.assertEqual((x["first_fit"], x["first_joint"]), (FIRST, FIRST))
        self.assertEqual(x["first_pair_confirmed"], FIRST+STEP)
        points[BASE] = 2188, 1556
        y = earlier(points, BASE)
        self.assertEqual((y["ever_pair"], y["current_pair"]), (1, 0))
        self.assertEqual(y["fit_breaks"], str(BASE))
        points[BASE] = 2189, 1555
        self.assertEqual(earlier(points, BASE)["fit_breaks"], "")
        self.assertEqual(earlier(points, BASE)["current_pair"], 0)

    def test_no_future_in_signal(self):
        end = MILESTONES[0]
        runs = histories(end)
        blocks = runs[7613]
        points, index = indexed(7613, blocks, end)
        first = signals(index, points, 7613, BASE)
        for t in (BASE+STEP, end):
            index[t].clear()
            points[t] = object()
        self.assertEqual(signals(index, points, 7613, BASE), first)
        self.assertEqual(first["answer_direction"], "tie")

    def test_loss_and_objective_can_disagree(self):
        end = MILESTONES[0]
        runs = histories(end)
        points, index = indexed(7613, runs[7613], end)
        for row in index[BASE]["rows"]:
            values = row["interval"]["C"]["mean"]
            values[0] += .125
            values[9] -= 2.
        record = signals(index, points, 7613, BASE)
        self.assertEqual(record["answer_direction"], "rise")
        self.assertEqual(record["objective_direction"], "fall")
        self.assertEqual(record["current_pair"], 1)

    def test_counts_and_perfect_start(self):
        for end, n in zip(MILESTONES, (6, 12), strict=True):
            report = analyze(histories(end), end)
            self.assertEqual(len(report["signals"]), n)
            self.assertEqual(len(report["changes"]), n*4)
            self.assertEqual(len(report["frequencies"]), 96)
            self.assertEqual(len(report["acquisition"]), 3)
            for c in report["frequencies"]:
                self.assertEqual(c["rises"]+c["falls"], 0)
                self.assertEqual(c["intervals"], n if c["direction"] == "tie" else 0)
                if c["orders"] == "familiar":
                    self.assertEqual(c["intervals"], c["already_perfect"])
            self.assertFalse(any(s["qualified"] for s in report["acquisition"]))

    def test_retain_and_loss(self):
        a, b = cell(576, 24), cell(576, 27)
        b["change"] = dict(retained=20, gained=7, lost=4)
        c = results(a, b, 576)
        self.assertEqual((c["strict_change"], c["joint_change"], c["original_end"]), (3, 3, 27))
        self.assertEqual(c["original_headroom"], 552)
        b["change"]["lost"] = 3
        with self.assertRaises(ValueError):
            results(a, b, 576)

    def test_incomplete_mixed_or_misordered(self):
        end = MILESTONES[0]
        rows = histories(end)
        for fault in ("missing", "order", "stream", "arch", "seed", "phase", "mini"):
            with self.subTest(fault=fault):
                bad = deepcopy(rows)
                if fault == "missing":
                    del bad[7612]
                elif fault == "order":
                    bad[7612].reverse()
                else:
                    bad[7612][-1]["design"][fault] = 7614
                with self.assertRaises(ValueError):
                    analyze(bad, end)
