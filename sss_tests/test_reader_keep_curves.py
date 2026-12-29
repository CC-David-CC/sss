"""Check every visible KEEP point and the difference between ties and retention."""

from io import StringIO
from itertools import product
from random import Random
import unittest
import xml.etree.ElementTree as ET

from sss_tests.test_reader_keep_tables import examples
from tools.residual.reader_keep_curves import (
    AFTER, ARMS, CUT, HISTORIES, LABEL, METRICS, N, SEEDS, SPLITS, START, chart, paths, records,
)
from tools.residual.reader_keep_tables import tables
from tools.residual.reader_substeps_lag_loss import csv_bytes

NS = "{http://www.w3.org/2000/svg}"


def sample():
    rng = Random(247)
    out = []
    for s, a, p in product(SEEDS, ARMS, SPLITS):
        starts = set(range(N))
        first = set(range({7612: 96, 7613: 48, 7614: 0}[s]))
        held = [first.copy(), first.copy()]
        for t in AFTER:
            sides = [first, first] if t == 0 else [
                {n for n in starts if rng.random() < 0.90} for j in range(2)]
            if a == "sham":
                sides[1] = sides[0]
            row = dict(seed=s, arm=a, panel=p, elapsed=t, n=N, initial=len(first), step=START+CUT+t)
            for j, name in enumerate(("discard", "keep")):
                held[j] &= sides[j]
                row[name] = len(sides[j])
                row[name+"_continuous"] = len(held[j])
                row[name+"_returned"] = len((sides[j] & first)-held[j])
                row[name+"_added"] = len(sides[j]-first)
            row["net"] = row["keep"]-row["discard"]
            for part in ("continuous", "returned", "added"):
                row[part] = row["keep_"+part]-row["discard_"+part]
            out.extend(dict(row, metric=m) for m in HISTORIES)
    rng.shuffle(out)
    return out


class KeepFigures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = sample()
        cls.bykey = {(r["seed"], r["arm"], r["panel"], r["metric"], r["elapsed"]): r for r in cls.rows}

    def test_every_point(self):
        for m, p in product(METRICS, SPLITS):
            rows = records(StringIO(csv_bytes(self.rows).decode()))
            root = ET.fromstring(chart(rows, m, p))
            self.assertEqual(len(root.findall(".//"+NS+"polyline")), 36)
            dots = [x.text for x in root.findall(".//"+NS+"g/"+NS+"title")]
            expected = []
            for a, s, label, branch, t in product(("target", "swap", "sham"), SEEDS,
                                                  ("Now", "Held"), ("discard", "keep"), AFTER):
                k = branch if label == "Now" else branch+"_continuous"
                n = self.bykey[s, a, p, m, t][k]
                expected.append(f"{s} {LABEL[a]}, {label}, {branch}, +{t:,}. {n}/{N}")
            self.assertEqual(dots, expected)

    def test_ambiguous_csv(self):
        for raw in ("", "seed,seed\n1,2", "a,b\n1", "a,b\n1,2,3"):
            with self.assertRaises(ValueError):
                list(records(StringIO(raw)))

    def test_uses_progress_rows(self):
        out = tables(*examples())
        data = paths(out["progress"])
        for _, a, b in data.values():
            self.assertEqual(a, b)

    def test_perfect_start_can_include_a_return(self):
        r = self.bykey[7612, "target", "fresh", "path", AFTER[-1]]
        self.assertEqual(r["keep_added"], 0)
        self.assertGreater(r["keep_returned"], 0)
        self.assertEqual(r["keep"], r["keep_returned"]+r["keep_continuous"])

    def test_unknown_plot_and_incomplete_comparisons(self):
        for m, p in (("path", "blind"), ("renamed", "fresh")):
            with self.assertRaises(ValueError):
                chart(self.rows, m, p)
        for bad in (self.rows[1:], self.rows+self.rows[:1]):
            with self.assertRaises(ValueError):
                chart(bad, "path", "fresh")

    def test_unshown_damage_is_rejected(self):
        for k, v in (("seed", True), ("step", START), ("n", "096"), ("net", "1.0"),
                     ("initial", -1), ("keep_added", 97), ("elapsed", 31)):
            with self.subTest(k=k), self.assertRaises(ValueError):
                paths([dict(self.rows[0], **{k: v})]+self.rows[1:])

    def test_returns_cannot_precede_a_miss(self):
        r = self.bykey[7612, "target", "fresh", "strict", 1]
        self.assertGreater(r["keep_continuous"], 0)
        bad = dict(r, keep_continuous=r["keep_continuous"]-1, keep_returned=1,
                   continuous=r["continuous"]-1, returned=r["returned"]+1)
        with self.assertRaisesRegex(ValueError, "impossible return"):
            paths([dict(bad, metric=q["metric"]) if
                   (q["seed"], q["arm"], q["panel"], q["elapsed"]) == (7612, "target", "fresh", 1)
                   else q for q in self.rows])

    def test_discard_control_cannot_change(self):
        r = self.bykey[7614, "sham", "validation", "strict", 3072]
        n = r["keep"]-1
        bad = dict(r, keep=n, keep_added=n, added=-1, net=-1)
        with self.assertRaisesRegex(ValueError, "Changed Sham"):
            paths([bad if q is r else q for q in self.rows])
