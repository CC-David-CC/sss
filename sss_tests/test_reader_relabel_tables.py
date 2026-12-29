"""Controls for the frozen two-read comparison, independent of any trained reader."""

from copy import deepcopy
from itertools import product
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest

from sss.suites.ascii_school.reader_compose import Request
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.structured_teaching import STOP
from tools.residual.reader_relabel import exchange, measure, other, requests
from tools.residual.reader_relabel_tables import (
    PANELS, SEEDS, STARTS, conclusions, emit, more_checks, reference, tables, verdict,
)


def reader(panel, excluded=None):
    """A fictional reader that follows every program except one spelling."""
    bank = requests(panel)
    swapped = [Request(exchange(q.table), q.key, other(q.ops)) for q in bank]

    def predicts(q):
        reply = (q.answer(), STOP) if q.ops != excluded else (0, 0)
        return reply, q.trace(), q.trace()

    def predictions(reqs):
        return list(zip(*map(predicts, reqs), strict=True))

    return measure(panel, predictions(bank), predictions(swapped))


def grid(readings):
    return {(switch, seed, panel): readings[panel] for switch, seed, panel in product(STARTS, SEEDS, PANELS)}


class RelabelTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dev = panels()
        cls.partial = {p: reader(dev[p], (1, 0)) for p in PANELS}
        cls.exact = {p: reader(dev[p]) for p in PANELS}

    def test_shortcut_depends_on_panel(self):
        census, bars = reference()
        self.assertEqual(len(bars), 32)
        self.assertEqual([census[p]["BA"]["different"] for p in PANELS], [508, 525])
        self.assertEqual([bars[p, "BA", "to_ab"] for p in PANELS], [11, 3])

    def test_avoiding_an_unseen_spelling_can_be_sufficient(self):
        result = tables(grid(self.partial))
        self.assertEqual({k: len(v) for k, v in result.items()},
                         dict(scores=192, edits=96, changes=432, checks=12, decisions=2))
        for check in result["checks"]:
            self.assertEqual((check["exact_net"], check["strict_net"], check["global_AB_net"]),
                             (576, 576, -576))
        for r in result["decisions"]:
            self.assertEqual((r["assisted"], r["practical"], r["global_gain_BA_loss_AB"]), (1, 1, 6))

    def test_originals_can_stay_the_same_as_groups_change(self):
        rows = tables(grid(self.partial))["changes"]
        chosen = {r["measure"]: r for r in rows if r["program"] == "AA" and r["policy"] == "to_ab"}
        self.assertEqual(chosen["exact"]["net"], 0)
        self.assertEqual(chosen["strict"]["net"], 576)
        for r in rows:
            self.assertEqual(sum(r[k] for k in ("neither", "kept", "gained", "lost")), 576)
            self.assertEqual(r["net"], r["gained"]-r["lost"])

    def test_perfect_ties_are_not_improvements(self):
        for row in tables(grid(self.exact))["decisions"]:
            self.assertEqual((row["improve"], row["assisted"], row["practical"]), (0, 0, 1))

    def test_disagreement_defeats_unanimity_within_its_own_fork(self):
        data = grid(self.partial)
        data[49152, 7613, "validation"] = self.exact["validation"]
        result = tables(data)
        early, late = result["decisions"]
        self.assertEqual((early["improve"], early["assisted"]), (6, 1))
        self.assertEqual((late["improve"], late["assisted"]), (5, 0))
        with self.assertRaises(ValueError):
            list(conclusions(result["checks"][:-1] + result["checks"][:1]))

    def test_exact_ties_strict_ties_and_integer_thresholds(self):
        _, bars = reference()
        key = dict(panel="fresh")
        item = deepcopy(self.exact["fresh"])
        direct = item["scores"]["BA"]["direct"]
        changed = item["scores"]["BA"]["to_ab"]
        direct["exact"], direct["strict"] = 521, 517
        for n, diff, strong, both in [(518, 0, 0, 0), (519, -1, 1, 0), (517, 1, 0, 0), (518, 1, 0, 1)]:
            changed["exact"], changed["strict"] = 521+diff, n
            item["scores"]["BA"]["global"]["exact"] = 521+diff
            row = verdict(key, item, bars)
            self.assertEqual((row["at_90"], row["improvement"]), (strong, both))
        changed["strict"] = 11
        self.assertEqual(verdict(key, item, bars)["above_shortcuts"], 0)

    def test_incomplete_grid_or_unmatched_margins(self):
        failed = grid(self.exact)
        failed.pop((24576, 7613, "fresh"))
        with self.assertRaises(ValueError):
            tables(failed)
        item = deepcopy(self.partial["validation"])
        item["controls"]["BA"]["different"]["gain_with_rows"] -= 1
        with self.assertRaises(ValueError):
            more_checks(item)

    def test_nonconstant_interventions(self):
        rng = Random(19)
        dev = panels()["fresh"][:3]
        raw = requests(dev)

        def responses():
            symbols = [((q.answer(), STOP) if rng.randrange(2) else (rng.randrange(12), STOP)) for q in raw]
            routes = [(q.trace() if rng.randrange(2) else (0, 0)) for q in raw]
            return symbols, routes, routes

        for _ in range(5):
            more_checks(measure(dev, responses(), responses()))


class Files(unittest.TestCase):
    def test_grid_calls_verifier_and_rejects_swapped_names(self):
        from tools.residual.reader_relabel_tables import grid as collect

        with TemporaryDirectory() as t:
            folder = Path(t)
            for switch, seed in product(STARTS, SEEDS):
                path = folder/f"relabel-{switch}-{seed}.json"
                path.write_text(json.dumps(dict(switch=switch, seed=seed, step=73728, scores={"fresh": 1, "validation": 2})))
            seen = []

            def check(record, root):
                self.assertEqual(root, folder)
                seen.append((record["switch"], record["seed"]))
                return record

            values = collect(folder, check)
            self.assertEqual(seen, list(product(STARTS, SEEDS)))
            self.assertEqual(len(values), 12)
            self.assertEqual(values[24576, 7612, "validation"], 2)
            path.write_bytes((folder/"relabel-24576-7612.json").read_bytes())
            with self.assertRaises(ValueError):
                collect(folder, check)
            path.write_text('{"seed":7612,"seed":7614}')
            with self.assertRaises(ValueError):
                collect(folder, check)

    def test_output_is_exact_and_never_overwritten(self):
        with TemporaryDirectory() as t:
            folder = Path(t)
            data = {"a": [dict(seed=7612, n=96)], "b": [dict(seed=7614, n=96)]}
            b = folder/"relabel-b.csv"
            b.write_bytes(b"earlier")
            with self.assertRaises(ValueError):
                emit(folder, data, True)
            self.assertFalse((folder/"relabel-a.csv").exists())
            self.assertEqual(b.read_bytes(), b"earlier")
            b.unlink()
            emit(folder, data, True)
            self.assertEqual(emit(folder, data), {"relabel-a.csv": 1, "relabel-b.csv": 1})
            self.assertEqual(b.read_bytes(), b"seed,n\n7614,96\n")
            b.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                emit(folder, data)

    def test_solver_and_policy_coverage_are_required(self):
        from tools.residual.reader_relabel_controls import study
        from tools.residual.reader_relabel_tables import thresholds

        census, default = reference()
        rows = list(study())
        self.assertEqual(thresholds(rows, census), default)
        with self.assertRaises(ValueError):
            thresholds(rows[:-1], census)
        with self.assertRaises(ValueError):
            thresholds(rows+[rows[0]], census)
        next(r for r in rows if r["method"] == "solver")["strict"] = 575
        with self.assertRaises(ValueError):
            thresholds(rows, census)
