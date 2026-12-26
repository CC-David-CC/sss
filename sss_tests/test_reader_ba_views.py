from pathlib import Path
import unittest

from sss.suites.ascii_school.reader_address import tables
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, PROGRAMS, views
from tools.residual.reader_ba_views import census, load, observations, separate


def familiar_solver(groups):
    # Deliberately wrong on every BA call, including cross-program edits.
    hits = [{name: r.ops != OMIT for name, r in g.items()} for g in groups]
    return dict(exact=sum(h["original"] for h in hits), strict=sum(all(h.values()) for h in hits),
                common=dict(families=len(hits), exact=sum(sum(h.values()) for h in hits)),
                edits={k: dict(both=sum(h["original"] and h[k] for h in hits),
                               flips=len(hits) if k == "key" else 0) for k in ("key", "order")})


class FoldOverlap(unittest.TestCase):
    def test_perfect_except_ba(self):
        pairs = tables()["validation"][:2]
        n = census(pairs)
        self.assertEqual(n, 24)
        a, b = [familiar_solver([views(pair, k, ops) for pair in pairs for ops in PROGRAMS
                                 if (ops == OMIT) == ba for k in KEYS]) for ba in (False, True)]
        self.assertEqual(separate(a, b, n), ((72, 72, 72, 72, 0, 24), (0, 0, 24, 0, 0, 0)))
        with self.assertRaisesRegex(ValueError, "coverage"):
            separate(dict(a, strict=25), b, n)
        a["common"]["exact"] -= 1
        with self.assertRaisesRegex(ValueError, "reordered"):
            separate(a, b, n)

    def test_all_original_readings(self):
        path = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired"
        sizes = {"practice": 768, "validation": 576}
        seen = 0
        endpoints = {"practice": [], "validation": []}
        for k in ("2", "-rotation4", "-rotation6", "-rotation8"):
            for run in load(path/f"BA{k}.jsonl"):
                for row in run["rows"]:
                    for split, layer, (familiar, _) in observations(row, sizes):
                        seen += 1
                        if row["step"] == 2304 and layer == 8:
                            endpoints[split].append(familiar)
        self.assertEqual(seen, 24*7*2*4)
        for split, expected in (("practice", (236, 20)), ("validation", (161, 5))):
            self.assertEqual(tuple(max(r[i] for r in endpoints[split]) for i in (0, 1)), expected)
        self.assertEqual(endpoints["validation"].count((144, 0, 0, 144, 0, 0)), 20)
