"""Non-model REHEARSE tests with paired success paths and known practice outcomes."""

from collections import Counter
from copy import deepcopy
from itertools import product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest

from sss_tests.test_reader_sustain_timeline import fixture as short, histogram, pair, pick
from tools.residual.reader_rehearse_timeline import (
    ANCHORS, ARMS, CUT, END, HISTORIES, N, SEEDS, SIZES, SPLITS, START, TIMES,
    decisions, emit, tables, trajectory,
)
from tools.residual.reader_sustain_timeline import OFFSETS


def fixture():
    """Expand a control trace into the longer clock. The original pre-withdrawal rows repeat."""
    data = {s: deepcopy(r) for s, r in short().items()}
    steps = list(range(8))+[7]*8+list(range(8, 16))
    for r in data.values():
        for arm in r["arms"].values():
            arm["rows"] = [dict(arm["rows"][j], offset=t, step=START+t,
                                fit={"AA": 96, "AB": 96 if t else 0, "BB": 96})
                           for t, j in zip(TIMES, steps, strict=True)]
        for k in ("histories", "cohistories"):
            for row in r[k]:
                m = Counter()
                for mask, n in row["counts"]:
                    m[sum((mask >> j & 1) << i for i, j in enumerate(steps))] += n
                row["counts"] = [list(a) for a in sorted(m.items())]
        for k in ("pairs", "joint"):
            old = r[k]
            r[k] = [dict(row, offset=t) for t, j in zip(TIMES, steps, strict=True)
                    for row in old if row["offset"] == OFFSETS[j]]
    return data


def fabricated():
    for s, p, a, m in product(SEEDS, SPLITS, ARMS, HISTORIES):
        for h in ANCHORS:
            for t in TIMES[TIMES.index(h):]:
                v = 38 if a == "target" else 15
                v += 5 if t >= 26112 else 0
                yield dict(seed=s, panel=p, arm=a, anchor=h, offset=t, metric=m,
                           correct=v, kept=v if t == END else None, protected=v-5)


class SuccessHistory(unittest.TestCase):
    def test_independent_sets_on_all_observed_pairs(self):
        random = Random(173)
        for _ in range(9):
            groups = [set(random.sample(range(N), random.randrange(N+1))) for _ in TIMES]
            hist = histogram(groups)
            for anchor in ANCHORS:
                seen = []
                for r in trajectory(hist, anchor):
                    x = groups[TIMES.index(r["offset"])]
                    if seen:
                        self.assertEqual({k: r[k] for k in ("kept", "lost", "gained")}, pair(seen[-1], x))
                        self.assertEqual(len(x-set.union(*seen)), r["first_pass"])
                        self.assertEqual(len(set.intersection(*seen)-x), r["first_loss"])
                    else:
                        self.assertIsNone(r["kept"])
                    seen.append(x)
                    always = set.intersection(*seen)
                    self.assertEqual(len(always), r["protected"])
                    self.assertEqual(len((x&seen[0])-always), r["returned"])
                    self.assertEqual(len(x-seen[0]), r["acquired"])
                    self.assertEqual(N-len(set.union(*seen)), r["never"])

    def test_wrong_anchor_or_truncated_histogram(self):
        for counts, anchor in (([[0, 95]], 0), ([[1 << 24, 96]], CUT), ([[3, 96]], 3072)):
            with self.assertRaises(ValueError):
                list(trajectory(counts, anchor))

    def test_first_miss_then_return(self):
        full = (1 << 24)-1
        rows = list(trajectory([[full ^ (1 << 16), N]], CUT))
        self.assertEqual(len(rows), 9)
        self.assertEqual((rows[1]["first_loss"], rows[2]["returned"], rows[-1]["protected"]), (96, 96, 0))


class Decisions(unittest.TestCase):
    def test_late_rise_requires_same_starts(self):
        raw = list(fabricated())
        self.assertTrue(all(r["all_six"] for r in decisions(raw)[1]))
        item = pick(raw, seed=7612, panel="fresh", arm="target", anchor=0, offset=END, metric="BA_strict")
        item["kept"] = 38
        rises = decisions(raw)[1]
        self.assertEqual(sum(not r["passed"] for r in rises), 1)
        self.assertEqual(sum(not r["all_six"] for r in rises), 6)

    def test_failure_of_continuous_retention_vetoes_a_lead(self):
        raw = list(fabricated())
        self.assertTrue(all(r["sustained"] for r in decisions(raw)[0]))
        row = pick(raw, seed=7614, panel="validation", arm="target", anchor=CUT, offset=END, metric="strict")
        row["protected"] = 15
        gates = decisions(raw)[0]
        self.assertEqual(sum(not r["passed"] for r in gates), 1)
        self.assertEqual(sum(not r["sustained"] for r in gates), 4)
        self.assertEqual(pick(gates, interface="external", offset=END, measure="protected")["swap_strict"], 0)

    def test_incomplete_cells(self):
        rows = list(fabricated())
        with self.assertRaises(ValueError):
            decisions(rows[:-1]+rows[:1])


class CompleteStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = fixture()
        cls.out = tables(cls.reports)

    def test_dose_and_clock(self):
        tab = self.out
        self.assertEqual({k: len(v) for k, v in tab.items()}, SIZES)
        for row in tab["series"]:
            self.assertEqual(row["composition_examples"], 8*row["offset"])
            dose = min(196608, row["composition_examples"])
            self.assertEqual(row["field_evaluated"], dose)
            self.assertEqual(row["field_applied"], 0 if row["arm"] == "sham" else dose)
            self.assertEqual(row["path"]+row["a_only_failed"]+row["b_only_failed"]+row["both_failed"], N)
        for check in tab["fit"]:
            self.assertEqual(check["first_fit"], 3072)
            self.assertEqual(check["earlier_high"], 1)
            self.assertEqual(check["triage"], "acquired")

    def test_pair_direction(self):
        v = {arm: pick(self.out["series"], seed=7613, panel="fresh", arm=arm, offset=END)
             for arm in ARMS}
        for row in self.out["effects"]:
            if (row["seed"], row["panel"], row["offset"]) != (7613, "fresh", END):
                continue
            a, b = row["contrast"].split("_minus_")
            self.assertEqual(v[a][row["metric"]]-v[b][row["metric"]], row["net"])
            self.assertEqual(row["net"], row["gained"]-row["lost"])
            self.assertEqual(sum(row[k] for k in ("kept", "lost", "gained", "neither")), 96)

    def test_missing_rows_and_bad_intersections(self):
        for error in ("short", "offset", "joint", "training", "pair", "duplicate", "mask"):
            data = deepcopy(self.reports)
            r = data[7612]
            if error == "short":
                r["arms"]["swap"]["rows"].pop()
            elif error == "offset":
                r["arms"]["target"]["rows"][1]["step"] = START
            elif error == "joint":
                r["joint"][0]["kept"] += 1
            elif error == "training":
                r["arms"]["target"]["rows"][0]["fit"]["AA"] = 97
            elif error == "pair":
                r["pairs"][1]["lost"] += 1
            elif error == "duplicate":
                r["cohistories"].append(r["cohistories"][0])
            else:
                r["histories"][0]["counts"][0][0] ^= 1
            with self.subTest(error=error), self.assertRaises(ValueError):
                tables(data)

    def test_write_read_and_protect(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            emit(self.out, True, root)
            emit(self.out, False, root)
            file = root/"rehearse-fit.csv"
            self.assertEqual(len(file.read_bytes().splitlines()), 10)
            file.write_bytes(b"changed")
            for write in (True, False):
                with self.assertRaises(ValueError):
                    emit(self.out, write, root)
            self.assertEqual(file.read_bytes(), b"changed")


class PublicFiles(unittest.TestCase):
    def test_load_rejects_crossed_files_and_storage_schedules(self):
        from unittest.mock import patch
        from tools.residual.reader_rehearse_timeline import load

        with TemporaryDirectory() as d, patch("tools.residual.reader_rehearse.verify") as verify:
            parent = Path(d)
            paths = [parent/f"rehearse-{s}.json" for s in SEEDS]
            for path, s in zip(paths, SEEDS, strict=True):
                path.write_text('{"seed": '+str(s)+'}')
            def read(data, root):
                self.assertEqual(root, parent)
                schedule = (CUT, END) if data["seed"] == 7612 else (END,)
                return dict(arms={a: dict(snapshots=[dict(offset=t) for t in schedule]) for a in ARMS})
            verify.side_effect = read
            with self.assertRaisesRegex(ValueError, "Different checkpoint"):
                load(parent)
            paths[0].write_text(paths[1].read_text())
            with self.assertRaisesRegex(ValueError, "Mislabeled"):
                load(parent)
            paths[0].write_text('{"seed": 7612, "seed": 7612}')
            with self.assertRaisesRegex(ValueError, "Repeated JSON"):
                load(parent)
