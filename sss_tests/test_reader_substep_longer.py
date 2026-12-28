"""Synthetic histories for the two follow-up milestones, with no additional measurements."""

from hashlib import sha256
from unittest import TestCase
from .test_reader_substep_lag_loss import block, cell

from tools.residual.reader_substeps_longer import (BASE, ENDS, FIRST, PANELS, PLAN, ROOT, SEEDS,
                                                   SKILLS, STEP, analyze, gates, history, trajectory)


def example(end, anchor=FIRST):
    return {t: (2189, 431) if t == anchor else (2188, 120) if t < anchor else
            (2189, 1556) for t in range(FIRST, end+1, STEP)}


class Timing(TestCase):
    def test_frozen(self):
        self.assertEqual(sha256((ROOT.parents[1]/"SUBSTEPS-LONGER.md").read_bytes()).hexdigest(), PLAN)

    def test_prior_and_new(self):
        for end in ENDS:
            p = example(end)
            x = trajectory(p, end)
            self.assertEqual((x["first_fit"], x["first_post_fit_start"], x["first_post_fit_confirmation"],
                              x["confirmation_lag"], x["original_qualified"], x["qualified"], x["status"]),
                             (FIRST, FIRST+STEP, FIRST+2*STEP, 2*STEP, 1, 1, "already present"))
            p = example(end, BASE-STEP)
            y = trajectory(p, end)
            self.assertEqual((y["first_post_fit_start"], y["first_post_fit_confirmation"], y["status"]),
                             (BASE, BASE+STEP, "later"))
            self.assertEqual(y["original_qualified"], 0)

    def test_practice_break_does_not_reset_first_fit(self):
        end = ENDS[0]
        p = example(end)
        p[BASE-STEP] = (2188, 1556)
        x = trajectory(p, end)
        self.assertEqual(x["first_fit"], FIRST)
        self.assertEqual(x["fit_breaks"], str(BASE-STEP))
        self.assertEqual(x["fit_recovered"], str(BASE))
        self.assertEqual((x["current_joint_pair"], x["qualified"]), (1, 0))
        self.assertIn(str(BASE-STEP), x["later_drops"])

    def test_break_and_return_in_fresh(self):
        end = ENDS[1]
        p = example(end)
        p[BASE+STEP] = (2189, 1555)
        self.assertEqual(trajectory(p, end)["status"], "recovered")
        p[end] = (2189, 1555)
        x = trajectory(p, end)
        self.assertEqual((x["status"], x["qualified"], x["original_qualified"]), ("faltered", 0, 1))

    def test_one_high_and_missed_interval(self):
        end = ENDS[1]
        p = example(end, end-STEP)
        x = trajectory(p, end)
        self.assertIsNone(x["first_post_fit_confirmation"])
        self.assertEqual((x["first_high"], x["status"]), (end, "unobserved"))
        p.pop(FIRST+STEP)
        with self.assertRaises(ValueError):
            trajectory(p, end)

    def test_already_high_and_no_fit(self):
        end = ENDS[0]
        p = example(end, FIRST+STEP)
        p[FIRST] = (2000, 1556)
        self.assertEqual(trajectory(p, end)["earlier_high"], str(FIRST))
        self.assertEqual(trajectory(p, end)["qualified"], 0)
        q = example(end)
        for count, label in ((432, "intermediate"), (1556, "high")):
            q[FIRST] = (2189, count)
            x = trajectory(q, end)
            self.assertEqual((x["level"], x["qualified"]), (label, 0))
        y = trajectory(dict.fromkeys(q, (2188, 1556)), end)
        self.assertIsNone(y["first_fit"])
        self.assertEqual(y["qualified"], 0)

    def test_bad_counts_or_horizon(self):
        end = ENDS[0]
        p = example(end)
        for values in ((2189, True), (2305, 0), (2160, 1729), (-1, 120)):
            with self.assertRaises(ValueError):
                trajectory({**p, FIRST: values}, end)
        with self.assertRaises(ValueError):
            trajectory(p, end+STEP)


def full(end):
    runs = {}
    for seed in SEEDS:
        rows = runs[seed] = []
        for step in range(FIRST, end+1, STEP):
            # First signal rises. New development scores stay unchanged.
            v = 1. if step >= BASE else 0.
            item = block(step-STEP, v, v)
            item["sha256"] = sha256(str((seed, step)).encode()).hexdigest()
            design, last = item["design"], item["rows"][-1]
            design.update(seed=seed, arch="packet", schedule="staged", mini=False, parameters=30451712)
            if rows:
                prev = rows[-1]
                design.update(parent=prev["sha256"], boundary=prev["rows"][-1]["model"])
            last["model"] = sha256(item["sha256"].encode()).hexdigest()
            scores = last["scores"] = {}
            for name in ("practice", *PANELS):
                n = 768 if name == "practice" else 576
                base = 2200 if name == "practice" else 1556
                scores[name] = dict(native=dict(cells=dict(familiar=cell(3*n, base), omitted=cell(n, 519))))
            rows.append(item)
    return runs


class Comparisons(TestCase):
    def test_complete_tables_and_timing(self):
        for end in ENDS:
            data = analyze(full(end), end)
            n = (end-BASE)//STEP
            self.assertEqual(len(data["signals"]), 3*n)
            self.assertEqual(len(data["forecasts"]), 12*n)
            self.assertEqual(len(data["readings"]), (1+(end-FIRST)//STEP)*18)
            self.assertEqual(len(data["strict"]), 6)
            self.assertEqual(len(data["extremes"]), 24)
            self.assertTrue(all(x["final"] == 1 for x in data["strict"]))
            self.assertTrue(all(x["delta"] is None for x in data["extremes"]))
            self.assertEqual(data["signals"][0]["anchor"], BASE)
            self.assertEqual(data["signals"][0]["answer_direction"], "rise")
            self.assertEqual(data["signals"][1]["answer_direction"], "tie")
            for row in data["frequencies"]:
                self.assertEqual(row["intervals"], row["ties"])

    def test_need_two_panels_and_same_groups(self):
        end = ENDS[0]
        runs = full(end)
        c = runs[7613][-1]["rows"][-1]["scores"]["validation"]["native"]["cells"]["omitted"]
        c["change"].update(retained=518, gained=1, lost=1)
        data = analyze(runs, end)
        failed, = [r for r in data["strict"] if not r["final"]]
        self.assertEqual((failed["seed"], failed["orders"], failed["breaks"]), (7613, "omitted", str(end)))
        with self.assertRaises(ValueError):
            gates(data["changes"][:-1])
        with self.assertRaises(ValueError):
            gates(data["changes"]+data["changes"][-1:])

    def test_all_largest_ties(self):
        end = ENDS[0]
        runs = full(end)
        for index in (-4, -2):
            c = runs[7613][index]["rows"][-1]["scores"]["fresh"]["native"]["cells"]["familiar"]
            c["stages"][-1]["exact"] += 10
            c["dependency"]["native"]["both"]["exact"] += 10
        moves = [r for r in analyze(runs, end)["extremes"] if r["seed"] == 7613
                 and r["orders"] == "familiar" and r["from_step"] == BASE]
        self.assertEqual({r["delta"] for r in moves}, {-10, 10})
        self.assertEqual([r["ties"] for r in moves], [2, 2])

    def test_seed_swap_phase_and_mismatch(self):
        end = ENDS[0]
        runs = full(end)
        with self.assertRaises(ValueError):
            analyze({7612: runs[7612]}, end)
        with self.assertRaises(ValueError):
            history(7612, runs[7613], end)
        block = runs[7612][-1]
        for key, value in dict(phase=1, stream=7613, boundary="z", parent="w", mini=True).items():
            bad = dict(block, design={**block["design"], key: value})
            with self.assertRaises(ValueError):
                history(7612, runs[7612][:-1]+[bad], end)

    def test_missing_and_conflicting_counts(self):
        end = ENDS[0]
        runs = full(end)
        last = runs[7614][-1]["rows"][-1]
        cells = last["scores"]["fresh"]["native"]["cells"]
        cells["omitted"]["change"]["gained"] = 1
        with self.assertRaises(ValueError):
            analyze(runs, end)
        cells["omitted"]["change"]["gained"] = 0
        cells["familiar"]["membership"]["strict"] = 111
        with self.assertRaises(ValueError):
            analyze(runs, end)
