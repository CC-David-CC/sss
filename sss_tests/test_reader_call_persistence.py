"""Check persistence on every four-start history and on targeted caller examples."""

from itertools import combinations_with_replacement, product
import unittest

from tools.residual.reader_call_persistence import benchmarks, compare, outcomes, retained, value_series


def observations(n, sets):
    old = set()
    for g in sets:
        yield dict(membership=dict(strict=len(g), n=n),
                   change=dict(retained=len(old & g), lost=len(old-g), gained=len(g-old)))
        old = g


def cohort(n):
    for group in combinations_with_replacement(product((0, 1), repeat=4), n):
        cols = [{i for i, row in enumerate(group) if row[k]} for k in range(4)]
        cells = list(observations(n, cols))
        a, b, c, d = cols
        truth = (len(b & c & d), len((b-a) & c), len((b-a) & c & d))
        yield cells, truth


def short():
    out = []
    for k in range(13):
        v = dict(membership=dict(n=32, strict=k), change=dict(retained=k-1, gained=1, lost=0),
                 stages=[dict(stop=32, exact=k+1)], block4=dict(right=32))
        out.append(dict(step=36864+k*3072, scores={"fresh": dict(fields={"26": v})}))
    return [dict(rows=out[:1]), dict(rows=out[1:5]), dict(rows=out[5:9]), dict(rows=out[9:])]


def example():
    def part():
        end = dict(stop=8, exact=4, strict=2, common=dict(families=8))
        paths = dict(both=dict(n=3, exact=2), second_miss=dict(n=2, exact=1),
                     first_miss=dict(n=3, exact=1))
        negatives = {k: dict(strict=0, exact=1, stop=8) for k in ("blind", "constant", "shifted")}
        return dict(stages=[{}, dict(native=[5, 0]), dict(native=[0, 4]), end],
                    dependency=dict(native=paths), membership=dict(n=8, strict=2),
                    controls=dict(**negatives, solver=dict(strict=8, exact=8, stop=8)))

    def caller(mode):
        return dict(first=4, valid=6, both=3, lost_after_first=1,
                    exact=7 if mode == "original" else 5, strict=2,
                    membership=dict(n=8, strict=1), stop=8 if mode == "original" else 6)

    cells = {f: part() for f in ("familiar", "omitted")}
    reuse = {k: {mode: {f: caller(mode) for f in cells} for mode in ("free", "shift", "original")}
             for k in ("26", "30")}
    fields = {k: dict(part(), block4=dict(right=7)) for k in ("26", "29", "30")}
    return dict(fields=fields, native=dict(cells=cells), reuse=reuse)


class Persistence(unittest.TestCase):
    def test_bounds_attainable(self):
        observed = {}
        estimates = {}
        for cells, truth in cohort(4):
            k = tuple((c["membership"]["strict"], c["change"]["retained"]) for c in cells)
            observed.setdefault(k, []).append(truth)
            results = retained(cells)
            estimates[k] = [(results[x+"_min"], results[x+"_max"])
                            for x in ("all", "new_through_middle", "new_through_end")]
        for k, values in observed.items():
            self.assertEqual(estimates[k], [(min(col), max(col)) for col in zip(*values)])

    def test_new_when_all_gained(self):
        groups = [set(), set(range(420)), set(range(15, 550)), set(range(44, 571))]
        r = retained(list(observations(576, groups)))
        self.assertEqual((420, 405, 405), (r["anchor_new"], r["new_through_middle_min"],
                                         r["new_through_middle_max"]))
        self.assertEqual((r["all_min"], r["all_max"]),
                         (r["new_through_end_min"], r["new_through_end_max"]))
        self.assertEqual((519, 0), (r["threshold"], r["first_pass"]))

    def test_two_intervals_are_not_three_readings(self):
        g = set(range(576))
        a, b = set(range(519)), set(range(57, 576))
        counts = retained(list(observations(576, [set(), a, g, b])))
        self.assertEqual((counts["first_pass"], counts["last_pass"]), (1, 1))
        self.assertEqual((counts["all_min"], counts["all_max"], counts["all_confirmed"]), (462, 519, 0))
        same = retained(list(observations(576, [set(), a, a, a])))
        self.assertEqual((same["all_min"], same["all_max"], same["all_confirmed"]), (519, 519, 1))

    def test_matching_required(self):
        data = list(observations(6, [{0}, {0}, {1, 2}, set()]))
        for changed in (data[:2], data+[data[-1]], data[:3]+[data[0]]):
            with self.assertRaises(ValueError):
                retained(changed)
        data[1]["membership"]["n"] += 1
        with self.assertRaises(ValueError):
            retained(data)

    def test_directions(self):
        def many(count):
            return retained(list(observations(576, [set(range(count))]*4)))
        data = {split: dict(native=many(20)) for split in ("fresh", "validation")}
        for a, b, signs in ((19, 0, (0, 1)), (20, 100, (0, 0)), (2, 90, (0, 0)), (30, 40, (1, 0))):
            data["fresh"]["26_free"] = many(a)
            data["validation"]["26_free"] = many(b)
            r = compare(data, "26_free")
            self.assertEqual((r["last_caller_advantage"], r["last_native_advantage"]), signs)
            self.assertEqual((r["last_fresh"], r["last_validation"]), (a-20, b-20))
        with self.assertRaises(ValueError):
            compare({"fresh": data["fresh"]}, "26_free")

    def test_short_value_clock(self):
        data = short()
        rows = list(value_series(data, "fresh"))
        self.assertEqual(len(rows), 12)
        self.assertEqual((rows[0]["step"], rows[-1]["step"]), (39936, 73728))
        self.assertEqual([row["gained"] for row in rows], [1]*12)
        data[1]["rows"].pop()
        with self.assertRaises(ValueError):
            list(value_series(data, "fresh"))

    def test_answer_without_both_calls(self):
        by_id = {(r["method"], r["family"]): r for r in outcomes(example())}
        self.assertEqual(len(by_id), 14)
        native = by_id["native", "omitted"]
        self.assertEqual((native["joint_rows"], native["joint_exact"], native["success"]), (3, 2, 4))
        self.assertIsNone(native["first"])
        p = by_id["30_free", "omitted"]
        self.assertEqual((p["final"], p["success"], p["final_only"], p["lost_after_first"]), (5, 3, 2, 1))
        self.assertEqual((p["six"], p["final_six"]), (1, 2))
        control = by_id["26_original", "familiar"]
        self.assertGreater(control["final"], control["valid"])
        self.assertEqual(control["success"], 3)

    def test_impossible_paths(self):
        for change in (dict(valid=5), dict(first=5, lost_after_first=2),
                       dict(both=5, lost_after_first=-1), dict(both=3.0), dict(exact=6)):
            p = example()
            p["reuse"]["26"]["shift"]["omitted"].update(change)
            with self.assertRaises(ValueError):
                list(outcomes(p))
        p = example()
        p["native"]["cells"]["familiar"]["dependency"]["native"]["both"]["exact"] = 3
        with self.assertRaises(ValueError):
            list(outcomes(p))

    def test_benchmarks(self):
        p = example()
        rows = list(benchmarks(p))
        self.assertEqual((len(rows), sum(r["row"] == 7 for r in rows)), (25, 3))
        self.assertEqual(sum(r["method"] == "solver" for r in rows), 5)
        for key, change in (("solver", dict(strict=7)), ("blind", dict(stop=0)),
                            ("constant", dict(exact=True)), ("shifted", dict(exact=9))):
            p = example()
            p["fields"]["30"]["controls"][key].update(change)
            with self.assertRaises(ValueError):
                list(benchmarks(p))
