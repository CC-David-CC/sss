"""First-call multiplicity, type versus identity, and cross-study parent controls."""

from copy import deepcopy
from itertools import product
import json
import unittest

from sss.suites.ascii_school.reader_compose import PROGRAMS, OMIT
from sss.suites.ascii_school.reader_substeps import emitted_key, STOP
from tools.residual import reader_key_emission as k


def sample():
    # A has one correct and one valid-but-wrong key. B has no stopped key.
    # Each A call serves two successors while each B call is in both strata.
    f = dict(membership=dict(n=4), stages=[dict(exact=1, stop=3)],
             block4=dict(right=3, right_exact=1, missed_exact=0))
    aa = dict(membership=dict(n=6), first=2, valid=4)
    ba = dict(membership=dict(n=2, strict=0), first=0, valid=0, both=0)
    return dict(fields={"30": f}, reuse={"30": dict(free=dict(familiar=aa, omitted=ba))})


class FirstCalls(unittest.TestCase):
    def test_full_small_census(self):
        for prompt in (26, 30):
            start = 14 if prompt == 26 else 0
            # Correct, wrong but in range, wrong vocabulary, or no stop.
            cases = ((start, STOP), (start+1, STOP), (12, STOP), (start, 0))
            for originals in product(cases, repeat=4):
                codes = [emitted_key(symbol, stop, prompt) for symbol, stop in originals]
                for criterion in (lambda x: x is not None, lambda x: x == 0):
                    hits = [criterion(x) for x in codes]
                    programs = {op: sum(hits[2*op[0]:2*op[0]+2]) for op in PROGRAMS}
                    hidden = programs.pop(OMIT)
                    self.assertEqual(k.unique_first(sum(programs.values()), hidden, 4),
                                     (sum(hits[:2]), sum(hits[2:])))
                values = k.partition(4, codes.count(0), 4-codes.count(None),
                                     sum(stop == STOP for _, stop in originals))
                self.assertEqual(tuple(values.values()), tuple(originals.count(x) for x in cases))

    def test_invalid_strata(self):
        for pair in ((3, 0, 4), (2, 3, 4), (6, 0, 4), (0, 2, 4),
                     (1, 1, 3), (2., 0, 4), (2, False, 4), (0, 0, 0)):
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                k.unique_first(*pair)

    def test_wrong_type_and_wrong_key(self):
        out = k.emission(sample(), "30", 4)
        self.assertEqual((out["correct"], out["wrong_id"], out["outside"], out["no_stop"]), (1, 1, 1, 1))
        self.assertEqual((out["a_legal"], out["b_legal"]), (2, 0))

    def test_stop_bounds(self):
        for params in ((4, 0, 3, 2), (4, 2, 1, 3), (4, 3, 3, 5), (4, -1, 0, 1), (4, True, 1, 1)):
            with self.subTest(params=params), self.assertRaises(ValueError):
                k.partition(*params)

    def test_denominator_or_agreement(self):
        for key, val in (("n", 3), ("exact", 0), ("right_exact", 0), ("both", 1)):
            p = sample()
            r = p["fields"]["30"]
            target = dict(n=r["membership"], exact=r["stages"][0], right_exact=r["block4"],
                          both=p["reuse"]["30"]["free"]["omitted"])
            target[key][key] = val
            with self.subTest(key=key), self.assertRaises(ValueError):
                k.emission(p, "30", 4)

    def test_destination_never_a_key(self):
        with self.assertRaises(ValueError):
            k.emission(sample(), "29", 4)


class SuppliedBridge(unittest.TestCase):
    def test_both_failed_and_second_only(self):
        # Four observed starts. The first and last already work in both calls.
        b = (True, False, False, True)
        a = (True, True, False, True)
        hits = sum(x and y for x, y in zip(a, b))
        totals = k.component_counts(4, sum(b), sum(a), hits)
        self.assertEqual(totals, dict(ba_starts=4, a_at_true_key=3, b_only=0, a_only=1, neither=1))

    def test_all_small_masks(self):
        for x, y in product(product((False, True), repeat=4), repeat=2):
            z = list(zip(x, y))
            counts = k.component_counts(4, sum(x), sum(y), z.count((True, True)))
            self.assertEqual(counts["b_only"], z.count((True, False)))
            self.assertEqual(counts["a_only"], z.count((False, True)))
            self.assertEqual(counts["neither"], z.count((False, False)))

    def test_impossible_intersection(self):
        for a in ((4, 3, 3, 1), (4, 0, 2, 1), (4, 4, 3, 4), (0, 0, 0, 0), (4, True, 0, 0)):
            with self.subTest(a=a), self.assertRaises(ValueError):
                k.component_counts(*a)

    def test_actual_destinations_and_duplicated_key(self):
        table, other = k.panels()["fresh"][0]
        positions = {(row[0], row[1]): row[3]-14 for row in table}
        observed = [positions[i, 13] for i in range(12)]
        self.assertEqual(k.destinations(table), observed)
        self.assertEqual(k.destinations(other), observed)
        # Both B(0) and B(1) now point to the same A input.
        dup = tuple((i, j, d, positions[0, 13]+14 if (i, j) == (1, 13) else v) for i, j, d, v in table)
        with self.assertRaises(ValueError):
            k.destinations(dup)

    def test_real_contrast(self):
        endpoints = [json.loads(line) for line in (k.ROOT/"switch-49152-52224.jsonl").read_bytes().splitlines()]
        for block, b, a, both in zip(endpoints, (19, 18, 71), (38, 20, 45), (1, 0, 9), strict=True):
            rows = dict(k.calls(block["rows"][-1]["scores"]["fresh"], 1152))
            self.assertEqual(rows["30"]["neither"], 576-a)
            self.assertEqual(rows["30"]["outside"], 1152)
            self.assertEqual(rows["26"]["b_only"], b-both)
            self.assertEqual(rows["26"]["a_only"], a-both)
            self.assertEqual(rows["26"]["neither"], 576-a-b+both)


class FieldParent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parents = [json.loads(line) for line in (k.ROOT/"p4-49152.jsonl").read_bytes().splitlines()]
        cls.refs = k.references()

    def test_match_all_frozen_readers(self):
        for parent in self.parents:
            k.match_parent(parent, *self.refs[parent["design"]["seed"]])

    def test_mismatched_checkpoint(self):
        cfg, old, live = self.refs[7612]
        with self.assertRaises(ValueError):
            k.match_parent(self.parents[0], cfg, dict(old, checkpoint="f"*64), live)

    def test_changed_controller_binding(self):
        cfg, old, live = self.refs[7612]
        wrong = deepcopy(live)
        wrong["7612/fresh"]["config"]["reader"] = self.refs[7613][0]["model"]
        with self.assertRaises(ValueError):
            k.match_parent(self.parents[0], cfg, old, wrong)

    def test_wrong_practice_order(self):
        cfg, old, live = self.refs[7612]
        with self.assertRaises(ValueError):
            k.match_parent(self.parents[0], dict(cfg, order="e"*64), old, live)


if __name__ == "__main__":
    unittest.main()
