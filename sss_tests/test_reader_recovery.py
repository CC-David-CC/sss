import unittest
from collections import Counter

from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_recovery import fresh
from sss.suites.ascii_school.structured_teaching import RELEVANT, panels


class Panels(unittest.TestCase):
    def test_disjoint_and_balanced(self):
        old = {topology(x.rows) for data in panels().values() for g in data for x in g.values()}
        practice, test = fresh()
        self.assertEqual((len(practice), len(test)), (768, 48))
        for data in (practice, [g["original"] for g in test]):
            for key, n in ((lambda x: x.value, 12), (lambda x: x.query[1], 2), (lambda x: x.support(), 24)):
                counts = Counter(map(key, data))
                self.assertEqual(len(counts), n)
                self.assertEqual(set(counts.values()), {len(data)//n})
        seen = {topology(x.rows) for x in practice}
        self.assertEqual(len(seen), 768)
        self.assertTrue(seen.isdisjoint(old))
        seen.update(old)
        for group in test:
            self.assertEqual(len(group), 8)
            keys = {topology(x.rows) for x in group.values()}
            self.assertTrue(keys.isdisjoint(seen))
            seen.update(keys)
            for k, x in group.items():
                self.assertEqual(x.value != group["original"].value, k in RELEVANT)


class Comparisons(unittest.TestCase):
    def test_empty_interval_times_gradient_clear(self):
        from tools.residual.reader_recovery import initial
        row = dict(step=0, model="base", interval=None, train_s=.0002, elapsed=13.001, seconds=10.)
        initial(row, "base", 3.)
        initial(dict(row, train_s=0), "base", 3.)
        for changed in (dict(model="other"), dict(step=1), dict(interval=[0., 0., 0.]),
                        dict(train_s=-.001), dict(train_s=.002)):
            with self.assertRaises(ValueError):
                initial(row | changed, "base", 3.)

    def test_recovery_requires_same_damaged_families(self):
        from tools.residual.reader_recovery import recover
        up, down = [0, 1]*24, [1, 0]*24
        self.assertEqual(recover([1]*48, down, up, up), 24)
        self.assertEqual(recover([1]*48, down, up, down), 0)
        self.assertEqual(recover(down, down, up, up), 0)
        with self.assertRaises(ValueError):
            recover(up, [], down, down)

    def test_comparison_rejects_impossible_recovery(self):
        from tools.residual.reader_recovery import ARMS, TIMES, assess, contrast, key, transitions
        flags = {(a, t): [int(a in ("sham", "substitute") or a == "four" and t != "0")]*48
                 for a in ARMS for t in TIMES}
        totals = {k: sum(v) for k, v in flags.items()}
        result = dict(comparisons={key(a, i, b, j): contrast(flags[a, i], flags[b, j])
                                   for a, i, b, j in transitions()},
                      recovered={a: 48 if a == "four" else 0 for a in ARMS})
        self.assertEqual(assess(result, totals, True), dict(eligible=True, recovery=["four"], substitution=["0"]))
        self.assertFalse(assess(result, totals, False)["recovery"])
        result["recovered"]["six"] = 1
        with self.assertRaises(ValueError):
            assess(result, totals, True)

    def test_sealed_7611_readers(self):
        import json
        from pathlib import Path
        from sss.records import digest, file_sha256
        from tools.residual.reader_recovery import check, fingerprint, references

        practice, panel = fresh()
        pins = digest([x.tokens() for x in practice]), fingerprint(panel)
        refs = {r["cell"]: r for r in references() if r["seed"] == 7611}
        root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        seals = {
            "packet_route": "e8dcb222bdaea9f3f68bc2d2d08a9fd8d31dd770dfbd51b4162bc5eb7ad6237b",
            "packet_baseline": "83ce0f64227e4f8f1f57d06b636bf1a1f53e8904f99760d433f3bee22aaf50a7",
            "sequence_route": "9af711af816e655382cce871f804b1f52fb85e8a81597d6c5cc8c20e3395cc72",
        }
        for name, seal in seals.items():
            path = root/f"recover-{name}.json"
            self.assertEqual(file_sha256(path), seal)
            data = json.loads(path.read_bytes())
            result = check(data, name, refs[name], *pins)
            for panel in ("old", "fresh"):
                self.assertEqual(result[panel], dict(eligible=name == "packet_route", recovery=[],
                                                     substitution=[]))
            if name == "packet_route":
                fresh_result = data["results"]["fresh"]
                self.assertEqual(fresh_result["recovered"]["four"], 18)
                self.assertEqual(fresh_result["comparisons"]["four:restored-four:96"]["lost"], 12)
            for r in data["runs"]:
                for row in [*r["rows"], r["restored"]]:
                    for x in row["panels"].values():
                        self.assertNotIn("private", x)
                        if name != "packet_route":
                            self.assertEqual(x["score"]["groups"], 0)

    def test_repeat_retains_substitute_negative_at_ceiling(self):
        import json
        from sss.records import digest, file_sha256
        from tools.residual.reader_exchange import ROOT
        from tools.residual.reader_recovery import check, fingerprint, references

        practice, panel = fresh()
        ref, = [r for r in references() if r["seed"] == 7311 and r["mode"] == "repeat"]
        path = ROOT/"recover-repeat.json"
        self.assertEqual(file_sha256(path), "cf9944ec3f61ce4dd1a6adeb3e99a73b4399e05b5b1d23162b7848db9fc6b583")
        data = json.loads(path.read_bytes())
        result = check(data, "repeat", ref, digest([x.tokens() for x in practice]), fingerprint(panel))
        for name in ("old", "fresh"):
            self.assertEqual(result[name], dict(eligible=True, recovery=[], substitution=[]))
            c = data["results"][name]["comparisons"]
            self.assertEqual(c["substitute:0-permuted:0"]["retained"], 48)
            self.assertEqual(c["substitute:96-permuted:96"]["retained"], 48)
        c = data["results"]["fresh"]["comparisons"]
        self.assertEqual(c["both:24-both:0"]["lost"], 8)
        self.assertEqual(c["both:96-both:24"]["gained"], 8)
        for r in data["runs"]:
            for row in [*r["rows"], r["restored"]]:
                for x in row["panels"].values():
                    self.assertNotIn("private", x)
