"""Keep the BA order probes separate from the six-view criterion."""

from copy import deepcopy
from itertools import product
import unittest

from tools.residual.reader_substeps_switch_programs import N, check_point, reverse_errors, selected, split


class ProgramTests(unittest.TestCase):
    def test_table_then_program_then_key(self):
        f, b = [0]*(3*N), [0]*N
        f[11] = f[36+12] = f[-1] = b[0] = 1
        parts = split(dict(familiar=f, omitted=b))
        self.assertEqual({k: (v.index(1), sum(v)) for k, v in parts.items()},
                         {"AA": (11, 1), "AB": (12, 1), "BB": (N-1, 1), "BA": (0, 1)})
        for wrong in (f[:-1], [False]+f[1:], [2]+f[1:]):
            with self.assertRaises(ValueError):
                split(dict(familiar=wrong, omitted=b))
        for end in (3072, 9217, 27648):
            with self.assertRaises(ValueError):
                selected({}, 7612, end)

    def test_error_bounds_enclose_every_three_request_response_pattern(self):
        # AB oracle is zero, BA oracle one. A third answer can be wrong for both.
        for pairs in product(tuple(product(range(3), repeat=2)), repeat=3):
            ab_errors = sum(a != 0 for a, _ in pairs)
            ba = sum(b == 1 for _, b in pairs)
            reverse = sum(b == 0 for _, b in pairs)
            d = dict(n=3, flips=sum(a != b for a, b in pairs),
                     both=sum(a == 0 and b == 1 for a, b in pairs))
            for cap in range(ab_errors, 4):
                lo, hi = reverse_errors(d, cap, ba, 3)
                self.assertLessEqual(lo, reverse)
                self.assertGreaterEqual(hi, reverse)
                if cap == 0:
                    self.assertEqual((lo, hi), (reverse, reverse))
        with self.assertRaises(ValueError):
            reverse_errors(dict(n=3, flips=1, both=2), 3, 2, 3)

    def test_all_familiar_calls_and_reorders_force_ab_and_bb(self):
        a = dict(exact=3*N, strict=N+9, edits=dict(order=dict(both=3*N)))
        b = dict(exact=6, strict=0)
        native = dict(cells=dict(familiar=dict(stages=[a]), omitted=dict(stages=[b])),
                      order=dict(equal=dict(n=4, flips=1, both=3),
                                 different=dict(n=N-4, flips=N-9, both=3)))
        successes = dict(AA=3, AB=N, BB=6, BA=0)
        self.assertEqual(check_point(native, successes)[-2:], (5, 5))
        for wrong in (dict(AA=4, AB=N-1), dict(AA=4, BB=5), dict(BA=1)):
            with self.assertRaises(ValueError):
                check_point(native, dict(successes, **wrong))
        altered = deepcopy(native)
        altered["order"]["equal"]["both"] -= 1
        with self.assertRaises(ValueError):
            check_point(altered, successes)

    def test_measured_6144_passes_and_retention(self):
        import json

        from sss.records import file_sha256
        from tools.residual.reader_substeps_switch_programs import FORKS, ROOT, load, report

        path = ROOT/"switch-programs-6144.json"
        self.assertEqual(file_sha256(path), "eb242bb7a15873b93fa2f4f0c366b01b5df11611756fba1eefa1c0208231b21b")
        data = json.loads(path.read_bytes())
        runs = {f: load(f, f+6144) for f in FORKS}
        tables = report(runs, data, 6144)
        self.assertIn("|7614|fresh|24576|3|1|0|468|565|462|29|46|8|1|3|0|", tables["programs"])
        self.assertIn("|7614|fresh|24576|1722|47|6|68|58|10|508|460|36|42|54|", tables["orders"])
        self.assertIn("|7613|fresh|AB|0|9|16|551|7|11|31|6|", tables["shifts"])
        body = (ROOT/"SWITCH-PROGRAMS.md").read_text()
        for section in tables.values():
            self.assertIn(section, body)
        for bad in ("endpoint", "counts", "panel", "retention"):
            altered = deepcopy(data)
            r = altered["seeds"]["7614"]
            if bad == "endpoint":
                r["pins"].reverse()
            elif bad == "counts":
                r["panels"]["fresh"]["AB"]["patterns"][0] += 1
            elif bad == "retention":
                runs[FORKS[0]][7614][-1]["rows"][0]["scores"]["fresh"]["native"]["cells"][
                    "familiar"]["change"]["retained"] -= 1
            else:
                r["panels"].pop("fresh")
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                report(runs, altered, 6144)
